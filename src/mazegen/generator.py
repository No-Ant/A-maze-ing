from collections import deque
import random


N, E, S, W = 1, 2, 4, 8

moves: dict[tuple[int, int], tuple[int, int]] = {
    (0, 1): (N, S),
    (-1, 0): (E, W),
    (0, -1): (S, N),
    (1, 0): (W, E)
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
            width: int,
            height: int,
            entry: tuple[int, int],
            exit: tuple[int, int],
            output_file: str,
            perfect: bool,
            seed: int
              ) -> None:
        self.grid = [[15] * width for i in range(height)]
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

    def is_open_cell(
        self,
        cell: tuple[int, int],
        closed: tuple[int, int]
    ) -> bool:
        x, y = cell
        if not self.in_bounds(x, y):
            return False
        options: list[tuple[int, int]] = [
                (x + 1, y),
                (x - 1, y),
                (x, y + 1),
                (x, y - 1)
            ]
        options.remove(closed)
        for option in options:
            x, y = option
            if not self.in_bounds(x, y):
                return False
            if not self.is_open(cell, option):
                return False
        return True

    def is_open_3x3(self, x: int, y: int) -> bool:
        if not self.is_open_cell((x + 1, y), (x + 2, y)):
            return False
        if not self.is_open_cell((x - 1, y), (x - 2, y)):
            return False
        if not self.is_open_cell((x, y + 1), (x, y + 2)):
            return False
        if not self.is_open_cell((x, y - 1), (x, y - 2)):
            return False
        return True

    def find_center(
        self,
        og: tuple[int, int],
        nxt: tuple[int, int]
    ) -> tuple[int, int]:
        x, y = og
        nx, ny = nxt
        opened = [moves[(x - nx, y - ny)][0]]
        options: list[tuple[int, int]] = [
                (x + 1, y),
                (x - 1, y),
                (x, y + 1),
                (x, y - 1)
            ]
        for option in options:
            nx, ny = option
            wall = moves[(x - nx, y - ny)][0]
            if self.is_open((x, y), (nx, ny)):
                opened.append(wall)
        cx = x + 1 if E in opened else x - 1
        cy = y + 1 if S in opened else y - 1
        return (cx, cy)

    def creates_3x3(self, og: tuple[int, int], nxt: tuple[int, int]) -> bool:
        x, y = og
        nx, ny = nxt
        direction = moves[(x - nx, y - ny)][0]
        if (
            (
                direction != N and direction != S
                and not self.is_open((x, y), (x, y + 1))
                and not self.is_open((x, y), (x, y - 1))
            )
            or
            (
                direction != E and direction != W
                and not self.is_open((x, y), (x + 1, y))
                and not self.is_open((x, y), (x - 1, y))
            )
        ):
            return False
        cx, cy = self.find_center(og, nxt)
        return self.is_open_3x3(cx, cy)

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
            options = [
                (nx, ny) for nx, ny in options
                if self.in_bounds(nx, ny) and
                (nx, ny) not in visited
            ]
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
                        not self.creates_3x3((x, y), (nx, ny)) and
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

    def generate(self, rng: random.Random) -> None:
        self.rbt(rng)
        if not self.perfect:
            self.braid(rng)

    def solve(self) -> list[tuple[int, int]]:
        return self.breadth_first_search()
