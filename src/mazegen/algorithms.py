import random
from collections import deque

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


def write_output(
    grid: list[list[int]],
    file_path: str,
    entry: tuple[int, int],
    exit: tuple[int, int],
    path: list[tuple[int, int]]
) -> None:
    # only for testing
    width = len(grid[0])
    height = len(grid)
    try:
        with open(file_path, "w") as file:
            for y in range(height):
                if y != 0:
                    file.write("\n")
                for x in range(width):
                    file.write("{0:x}".format(grid[y][x]))
            file.write("\n\n")
            file.write(f"{entry[0]},{entry[1]}\n")
            file.write(f"{exit[0]},{exit[1]}\n")
            file.write(get_path(path))
    except (OSError, UnicodeDecodeError) as e:
        raise Exception(f"Error opening output file: {e}") from e


def draw(grid: list[list[int]]) -> str:
    # only for testing
    """Return the maze as a '+---+' style drawing."""
    height = len(grid)
    width = len(grid[0])
    lines: list[str] = []
    for y in range(height):
        top = "+"
        mid = ""
        for x in range(width):
            cell = grid[y][x]
            top += ("---" if cell & N else "   ") + "+"
            mid += "|" if cell & W else " "
            if cell == 15:
                mid += "███"
            elif cell.bit_count() == 3:
                mid += " º "
            else:
                mid += "   "
        mid += "|" if grid[y][width - 1] & E else " "
        lines.append(top)
        lines.append(mid)
    bottom = "+"
    for x in range(width):
        bottom += ("---" if grid[height - 1][x] & S else "   ") + "+"
    lines.append(bottom)
    return "\n".join(lines)


def is_open(
    grid: list[list[int]],
    og: tuple[int, int],
    nxt: tuple[int, int]
) -> bool:
    x, y = og
    nx, ny = nxt
    wall = moves[(x - nx, y - ny)][0]
    return not (grid[y][x] & wall)


def in_bounds(x: int, y: int, width: int, height: int) -> bool:
    # checks if the cell is in bounds
    return 0 <= x < width and 0 <= y < height


def ft_symbol(width: int, height: int) -> set[tuple[int, int]]:
    if width <= 7 or height <= 5:
        # if maze is too small returns no 42 symbol
        return set()
    cells = set()
    for y in range(5):
        for x in range(7):
            # first creates the symbol
            if drawing[y][x] == "#":
                cells.add((x, y))
    # then adds the offset based on the dimentions
    add_x = (width - 7) // 2
    add_y = (height - 5) // 2
    # set comprehension
    cells = {(x + add_x, y + add_y) for (x, y) in cells}
    return cells


# rtb is the perfect one
# basically randomly breaks a wall until it reaches a dead end
# when it does it returns to the previous cell and does the same thing
# everytime a cell is visited it goes to the visited set
# u cant break a wall that goes to a cell thats already visited
# the 42 symbol already starts in visited so it never breaks

# now this part in both algorithms
# dx, dy = x - nx, y - ny
# og_bit, nxt_bit = moves[(dx, dy)]
# grid[y][x] &= ~og_bit
# grid[ny][nx] &= ~nxt_bit

# first do x - nx and y - ny
# n stands for next
# doing that gives u the direction hence dx and dy
# then u get which wall to remove from og and nxt
# from the dict with the moves

# moves: dict[tuple[int, int], tuple[int, int]] = {
#     (0, 1): (N, S),
#     (-1, 0): (E, W),
#     (0, -1): (S, N),
#     (1, 0): (W, E)
# }

# dx, dy is gonna give u the key
# and ogbit and nxtbit are going to be the value
# then its just bit operations to break the walls
# if og bit is N then in bits its 0001
# so ~ogbit is 1110 (~ means not so opposite)
# grid is 15 so 1111
# the u do grid = 1111 & 1110
# keeps the ones that are both one so its equal to 1110
# which means now N is removed
# and the same for nxtbit except we're removing S


def rbt(
    grid: list[list[int]],
    start: tuple[int, int],
    rng: random.Random
) -> list[list[int]]:
    height = len(grid)
    width = len(grid[0])
    stack: list[tuple[int, int]] = [start]
    visited: set[tuple[int, int]] = {start}
    visited.update(ft_symbol(width, height))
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
            if in_bounds(nx, ny, width, height) and
            (nx, ny) not in visited
        ]
        if len(options) == 0:
            stack.pop()
            continue
        nxt: tuple[int, int] = rng.choice(options)
        nx, ny = nxt
        dx, dy = x - nx, y - ny
        og_bit, nxt_bit = moves[(dx, dy)]
        grid[y][x] &= ~og_bit
        grid[ny][nx] &= ~nxt_bit
        stack.append((nx, ny))
        visited.add((nx, ny))
    return grid


# braid is the non perfect one
# it gets the maze done in perfect and breaks dead ends
# iterates through every cell and checks if its a dead end
# grid bit_count != 3 ensures cells that arent a dead end are skipped
# from all the possible moves (options)
# it checks which walls are closed and then which of those are also dead ends
# dead ends are prefered 2 birds with one stone :)
# if theres none just chooses a closed wall at random


def braid(
    grid: list[list[int]],
    rng: random.Random
) -> list[list[int]]:
    height = len(grid)
    width = len(grid[0])
    symbol = ft_symbol(width, height)
    while True:
        change = False
        for y in range(height):
            for x in range(width):
                if grid[y][x].bit_count() != 3:
                    continue
                options: list[tuple[int, int]] = [
                    (x + 1, y),
                    (x - 1, y),
                    (x, y + 1),
                    (x, y - 1)
                ]
                options = [
                    (nx, ny) for nx, ny in options
                    if in_bounds(nx, ny, width, height) and
                    (nx, ny) not in symbol
                ]
                closed = [
                    (cx, cy) for cx, cy in options
                    if grid[y][x] & moves[(x - cx, y - cy)][0]
                ]
                if not closed:
                    continue
                dead_neighbours = [
                    (cx, cy) for cx, cy in closed
                    if grid[cy][cx].bit_count() == 3
                ]
                if dead_neighbours:
                    nx, ny = rng.choice(dead_neighbours)
                else:
                    nx, ny = rng.choice(closed)
                dx, dy = x - nx, y - ny
                og_bit, nxt_bit = moves[(dx, dy)]
                before = (grid[y][x], grid[ny][nx])
                grid[y][x] &= ~og_bit
                grid[ny][nx] &= ~nxt_bit
                if before != (grid[y][x], grid[ny][nx]):
                    change = True
        if not change:
            break
    return grid


def breadth_first_search(
    grid: list[list[int]],
    start: tuple[int, int],
    finish: tuple[int, int]
) -> list[tuple[int, int]]:
    visited: set[tuple[int, int]] = {start}
    queue = deque([(start, [start])])
    while queue:
        (x, y), path = queue.popleft()
        if (x, y) == finish:
            return path
        options: list[tuple[int, int]] = [
            (x + 1, y),
            (x - 1, y),
            (x, y + 1),
            (x, y - 1)
        ]
        options = [
            (nx, ny) for nx, ny in options
            if in_bounds(nx, ny, width, height) and
            (nx, ny) not in visited and
            is_open(grid, (x, y), (nx, ny))
        ]
        for option in options:
            queue.append((option, path + [option]))
            visited.add(option)
    return []


def get_path(path: list[tuple[int, int]]) -> str:
    i = 0
    str_path = ""
    for i in range(len(path) - 1):
        x = path[i][0] - path[i + 1][0]
        y = path[i][1] - path[i + 1][1]
        str_path += print_moves[moves[(x, y)][0]]
    return str_path


if __name__ == "__main__":
    width, height = 15, 13

    grid = [[15] * width for i in range(height)]

    rng = random.Random(random.randint(0, 10000000000000000))

    grid = rbt(grid, (0, 0), rng)
    path = breadth_first_search(grid, (0, 0), (12, 9))
    # grid = braid(grid, rng)
    write_output(grid, "output.txt", (0, 0), (12, 9), path)
    drawing = draw(grid)
    print(drawing)
    print(path)
    print(get_path(path))
