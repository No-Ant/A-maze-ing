from typing import NotRequired, TypedDict, Any, cast
from collections import deque
import sys
import os
import random

N, E, S, W = 1, 2, 4, 8

moves: dict[tuple[int, int], tuple[int, int]] = {
    (0, 1): (N, S),
    (-1, 0): (E, W),
    (0, -1): (S, N),
    (1, 0): (W, E)
}

print_moves = {
    1: "N",
    2: "E",
    4: "S",
    8: "W"
}

drawing: list[str] = [
    "#...###",
    "#.....#",
    "###.###",
    "..#.#..",
    "..#.###"
]

class MazeGenerator():
    def __init__(
            self,
            grid: list[list[int]],
            width: int,
            height: int,
            entry: tuple[int, int],
            exit: tuple[int, int],
            output_file: str,
            perfect: bool,
            seed
              ) -> None:
        self.grid = grid
        self.width = width
        self.height = height
        self.entry = entry
        self.exit = exit
        self.output_file = output_file
        self.perfect = perfect
        self.seed = seed

    # checks if the cell is in bounds
    def in_bounds(self, x: int, y: int) -> bool:
        return 0 <= x < self.width and 0 <= y < self.height


    def is_open(self, og: tuple[int, int], nxt: tuple[int, int]) -> bool:
        x, y = og
        nx, ny = nxt
        wall = moves[(x - nx, y - ny)][0]
        return not (self.grid[y][x] & wall)

    def ft_symbol(self) -> set[tuple[int, int]]:
        # if maze is too small returns no 42 symbol
        if self.width <= 7 or self.height <= 5:
            return set()
        cells = set()
        for y in range(5):
            for x in range(7):
                # first creates the symbol
                if drawing[y][x] == "#":
                    cells.add((x, y))
        # then adds the offset based on the dimentions
        add_x = (self.width - 7) // 2
        add_y = (self.height - 5) // 2
        # set comprehension
        cells = {(x + add_x, y + add_y) for (x, y) in cells}
        return cells


    def rbt(self, rng: random.Random) -> None:
        stack: list[tuple[int, int]] = [self.entry]
        visited: set[tuple[int, int]] = {self.entry}
        visited.update(self.ft_symbol())
        while len(stack) > 0:
            x, y = stack[-1]
            options: list[tuple[int, int]] = [
                (x + 1, y),
                (x - 1, y),
                (x, y + 1),
                (x, y - 1)
            ]
            options = [(nx, ny) for nx, ny in options if self.in_bounds(nx, ny) and (nx, ny) not in visited]
            if len(options) == 0:
                stack.pop()
                continue
            nxt: tuple[int, int] = rng.choice(options)
            nx, ny = nxt
            dx, dy = x - nx, y - ny
            og_bit, nxt_bit = moves[(dx, dy)]
            self.grid[y][x] &= ~og_bit
            self.grid[ny][nx] &= ~nxt_bit
            stack.append((nx, ny))
            visited.add((nx, ny))


    def braid(self, rng: random.Random) -> None:
        symbol = self.ft_symbol()
        while True:
            change = False
            for y in range(self.height):
                for x in range(self.width):
                    if self.grid[y][x].bit_count() != 3:
                        continue
                    options: list[tuple[int, int]] = [
                        (x + 1, y),
                        (x - 1, y),
                        (x, y + 1),
                        (x, y - 1)
                    ]
                    options = [
                        (nx, ny) for nx, ny in options
                        if self.in_bounds(nx, ny) and
                        (nx, ny) not in symbol
                    ]
                    closed = [
                        (cx, cy) for cx, cy in options
                        if self.grid[y][x] & moves[(x - cx, y - cy)][0]
                    ]
                    if not closed:
                        continue
                    dead_neighbours = [
                        (cx, cy) for cx, cy in closed
                        if self.grid[cy][cx].bit_count() == 3
                    ]
                    if dead_neighbours:
                        nx, ny = rng.choice(dead_neighbours)
                    else:
                        nx, ny = rng.choice(closed)
                    dx, dy = x - nx, y - ny
                    og_bit, nxt_bit = moves[(dx, dy)]
                    before = (self.grid[y][x], self.grid[ny][nx])
                    self.grid[y][x] &= ~og_bit
                    self.grid[ny][nx] &= ~nxt_bit
                    if before != (self.grid[y][x], self.grid[ny][nx]):
                        change = True
            if not change:
                break


    def breadth_first_search(self) -> list[tuple[int, int]]:
        visited: set[tuple[int, int]] = {self.entry}
        queue = deque([(self.entry, [self.entry])])
        while queue:
            (x, y), path = queue.popleft()
            if (x, y) == self.exit:
                return path
            options: list[tuple[int, int]] = [
                (x + 1, y),
                (x - 1, y),
                (x, y + 1),
                (x, y - 1)
            ]
            options = [
                (nx, ny) for nx, ny in options
                if self.in_bounds(nx, ny) and
                (nx, ny) not in visited and
                self.is_open((x, y), (nx, ny))
            ]
            for option in options:
                queue.append((option, path + [option]))
                visited.add(option)
        return []



class ConfigError(Exception):
    def __init__(self, message: str = "Config error!") -> None:
        super().__init__(message)


class Config(TypedDict):
    WIDTH: int
    HEIGHT: int
    ENTRY: tuple[int, int]
    EXIT: tuple[int, int]
    OUTPUT_FILE: str
    PERFECT: bool
    SEED: NotRequired[int]


def get_values(path: str) -> dict[str, Any]:

    values: dict = {}
    key_value: list = []
    try:
        with open(path, "r") as file:
            for line in file:
                line = line.rstrip("\r\n")
                key_value = line.split("=", 1)
                if not key_value[0].strip() or key_value[0].strip()[0] == "#":
                    continue
                if len(key_value) != 2:
                    raise ConfigError(
                        "The configuration file must contain "
                        "one KEY=VALUE pair per line!"
                    )
                if (
                    key_value[0] != key_value[0].strip()
                    or key_value[1] != key_value[1].strip()
                ):
                    raise ConfigError(
                        "Only empty lines or comments can "
                        "contain white spaces!"
                    )
                if key_value[0] == "OUTPUT_FILE":
                    if not key_value[1]:
                        raise ConfigError("OUTPUT_FILE must have a value!")
                if key_value[0] == "PERFECT":
                    if key_value[1].strip() == "True":
                        values[key_value[0]] = True
                        continue
                    elif key_value[1].strip() == "False":
                        values[key_value[0]] = False
                        continue
                    else:
                        raise ConfigError("PERFECT must be True or False!")
                if key_value[0] == "ENTRY" or key_value[0] == "EXIT":
                    coordinates: list = key_value[1].strip().split(",")
                    if len(coordinates) != 2:
                        raise ConfigError(
                            "Invalid coordinates: "
                            "both must follow the format x,y!"
                        )
                    for i in range(0, 2):
                        try:
                            coordinates[i] = int(coordinates[i])
                        except ValueError:
                            raise ConfigError(
                                "Invalid coordinates: both must be an int!"
                            ) from None
                    values[key_value[0]] = tuple(coordinates)
                    continue
                if key_value[0] == "WIDTH" or key_value[0] == "HEIGHT":
                    try:
                        values[key_value[0]] = int(key_value[1])
                    except ValueError:
                        raise ConfigError(
                            "Invalid dimensions: both must be an int!"
                        ) from None
                    continue
                if key_value[0] == "SEED":
                    try:
                        values[key_value[0]] = int(key_value[1])
                    except ValueError:
                        raise ConfigError(
                            "Invalid seed: must be an int!"
                        ) from None
                    continue
                values[key_value[0]] = key_value[1].strip()
        return values
    except (OSError, UnicodeDecodeError) as e:
        raise ConfigError(f"Error opening config file: {e}") from e


def validate_values(values: dict[str, Any]) -> Config:
    valid_parameters: list = [
        "WIDTH",
        "HEIGHT",
        "ENTRY",
        "EXIT",
        "OUTPUT_FILE",
        "PERFECT",
        "SEED"
    ]
    mandatory = [
        "WIDTH",
        "HEIGHT",
        "ENTRY",
        "EXIT",
        "OUTPUT_FILE",
        "PERFECT"
    ]
    for key in values:
        if key not in valid_parameters:
            raise ConfigError("Invalid key!")
    for key in mandatory:
        if key not in values:
            raise ConfigError(f"Missing key! Must have at least: {mandatory}")
    height = values["HEIGHT"]
    width = values["WIDTH"]
    entry_coord = values["ENTRY"]
    exit_coord = values["EXIT"]
    if height < 3 or width < 3:
        raise ConfigError("Maze must be at least a 3x3!")
    if exit_coord == entry_coord:
        raise ConfigError("Entry and exit must be different!")
    if entry_coord[0] not in range(0, width):
        raise ConfigError("Entry is out of bounds!")
    if exit_coord[0] not in range(0, width):
        raise ConfigError("Exit is out of bounds!")
    if entry_coord[1] not in range(0, height):
        raise ConfigError("Entry is out of bounds!")
    if exit_coord[1] not in range(0, height):
        raise ConfigError("Exit is out of bounds!")
    return cast(Config, values)


class display(MazeGenerator):

    def __init__(
        self,
        width: int,
        height: int,
        entry: tuple[int, int],
        exit: tuple[int, int],
        output_file: str,
        perfect: bool,
        seed: int,
    ) -> None:
        grid = [[15] * width for _ in range(height)]
        super().__init__(
            grid, width, height, entry, exit, output_file, perfect, seed
        )




    def generate(self, rng: random.Random) -> list[tuple[int, int]]:
        self.rbt(rng)
        if not self.perfect:
            self.braid(rng)
        return self.breadth_first_search()
    
    def display_cells(self) -> list[list[int]]:
        tiles = [[1 for i in range(2 * self.width + 1)] for i in range(2 * self.height + 1)]
        for y in range(self.height):
            for x in range(self.width):
                tx, ty = 2 * x + 1, 2 * y + 1
                if self.grid[y][x] == 15:
                     continue
                tiles[ty][tx] = 0
                if not self.grid[y][x] & E:
                    tiles[ty][tx + 1] = 0
                if not self.grid[y][x] & S:
                    tiles[ty + 1][tx] = 0
        return tiles


    def display_path(self, path: list[tuple[int, int]]) -> set[tuple[int, int]]:
        tiles: set[tuple[int, int]] = set()
        for (x1, y1), (x2, y2) in zip(path, path[1:]):
            tiles.add((2 * x1 + 1, 2 * y1 + 1))              # casa da célula de origem
            tiles.add((2 * x2 + 1, 2 * y2 + 1))              # casa da célula de destino
            tiles.add((x1 + x2 + 1, y1 + y2 + 1))            # casa entre as duas (a passagem)
        return tiles


    def display_maze(self, colors: list[str], path: str = "") -> None:


        tiles = self.display_cells()
        entry_tile = (2 * self.entry[0] + 1, 2 * self.entry[1] + 1)
        exit_tile = (2 * self.exit[0] + 1, 2 * self.exit[1] + 1)
        path_tiles = self.display_path(path) if path else set()
        for ty, row in enumerate(tiles):
            line = ""
            for tx, tile in enumerate(row):
                if (tx, ty) == entry_tile:
                    line += colors[1]
                elif (tx, ty) == exit_tile:
                    line += colors[2]
                elif (tx, ty) in path_tiles:
                    line += colors[3]
                elif tile:
                    line += colors[0]
                else:
                    line += "  "
            print(line)

WHITE = "\033[47m  \033[0m"
GREEN = "\033[48;2;34;51;0m  \033[0m"
RED = "\033[48;2;87;0;0m  \033[0m"
BLUE = "\033[48;2;0;0;87m  \033[0m"
PURPLE = "\033[48;2;66;0;66m  \033[0m"

WALL_PALETTE: list[str] = [WHITE, RED, GREEN, PURPLE, BLUE]


def colors_for(wall: str) -> list[str]:
    """Devolve [parede, entrada, saída, caminho] para uma cor de parede."""
    entry = WHITE if wall == RED else RED
    exit_color = PURPLE if wall == GREEN else GREEN
    path = BLUE if wall == WHITE else WHITE
    return [wall, entry, exit_color, path]

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Error: Please run with 'python3 a_maze_ing.py config.txt'")
        sys.exit(1)

    settings = validate_values(get_values(sys.argv[1]))
    width = settings["WIDTH"]
    height = settings["HEIGHT"]
    seed = settings.get("SEED", random.randint(0, 10**9))
    rng = random.Random(seed)

    show = display(
        width, height,
        settings["ENTRY"], settings["EXIT"],
        settings["OUTPUT_FILE"], settings["PERFECT"], seed,
    )
    if show.entry in show.ft_symbol() or show.exit in show.ft_symbol():
        print("Error: ENTRY and EXIT must not be inside the '42' pattern")
        sys.exit(1)

    path = show.generate(rng)
    CURR_DECISION = 0
    wall_index = 0

    while True:
        os.system("clear")
        print("=== A-Maze-ing ===")
        current_colors = colors_for(WALL_PALETTE[wall_index])
        show.display_maze(current_colors, path if CURR_DECISION == 2 else None)
        if not show.ft_symbol():
            print("Note: the maze is too small for the 42 pattern")
        print("1. Re-generate new maze")
        print("2. Show / Hide shortest path from start to exit")
        print("3. Rotate the wall colors")
        print("4. Quit")
        try:
            next_decision = int(input("Choice? (1-4): "))
        except (KeyboardInterrupt, EOFError):
            os.system("clear")
            break
        except ValueError:
            continue

        if next_decision == 1:
            show = display(
                width, height,
                settings["ENTRY"], settings["EXIT"],
                settings["OUTPUT_FILE"], settings["PERFECT"], seed,
            )
            path = show.generate(rng)
            CURR_DECISION = 0
        elif next_decision == 2:
            CURR_DECISION = 0 if CURR_DECISION == 2 else 2
        elif next_decision == 3:
            wall_index = (wall_index + 1) % len(WALL_PALETTE)
        elif next_decision == 4:
            os.system("clear")
            break