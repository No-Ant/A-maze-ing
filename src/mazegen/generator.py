"""Generate perfect and imperfect mazes as a grid of wall bitmasks.

Each cell is an int whose bits say which walls are still closed:

N = 1
E = 2
S = 4
W = 8

The value 15 means all four walls are closed.
"""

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
    """Create and carve a grid-based maze.

    Args:
        width: cells per row.
        height: cells per column.
        entry: (x, y) coordinates of the entry cell.
        exit: (x, y) coordinates of the exit cell.
        output_file: Path where the maze will be written.
        perfect: If True, one path between entry and exit.
        If False, Pac-man like maze.
        seed: Seed used to reproduce the same maze.
    """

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
        """Create a grid where every wall is closed."""
        self.grid = [[15] * width for i in range(height)]
        self.width = width
        self.height = height
        self.entry = entry
        self.exit = exit
        self.output_file = output_file
        self.perfect = perfect
        self.seed = seed

    def in_bounds(self, x: int, y: int) -> bool:
        """Check whether a cell lies inside the grid.

        Args:
            x: Column of the cell.
            y: Row of the cell.

        Returns:
            True if 0 <= x < width and 0 <= y < height.
        """
        return 0 <= x < self.width and 0 <= y < self.height

    def is_open(self, og: tuple[int, int], nxt: tuple[int, int]) -> bool:
        """Check whether there is no wall between two neighbouring cells.

        Args:
            og: Cell where the move starts.
            nxt: Neighbouring cell the move goes to.

        Returns:
            True if the wall between og and nxt is open.
        """
        x, y = og
        nx, ny = nxt
        wall = moves[(x - nx, y - ny)][0]
        return not (self.grid[y][x] & wall)

    def is_open_cell(
        self,
        cell: tuple[int, int],
        closed: tuple[int, int]
    ) -> bool:
        """Check whether a cell is open on every side except one.

        Args:
            cell: Cell to check.
            closed: Neighbour to ignore in the check.

        Returns:
            False if the cell is outside the grid or any other neighbour
            is walled off. True otherwise.
        """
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
        """Check whether the four arms around (x, y) are open.

        Args:
            x: Column of the centre cell.
            y: Row of the centre cell.

        Returns:
            True if the cells around (x, y) form an open arm in every
            direction.
        """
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
        """Find the cell that the 3x3 check is centred on for a passage.

        Args:
            og: Cell where the passage starts.
            nxt: Neighbouring cell the passage goes to.

        Returns:
            The (x, y) coordinates of the centre cell.
        """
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
        """Check whether opening a passage would create an open 3x3 area.

        Args:
            og: Cell where the passage starts.
            nxt: Neighbouring cell the passage goes to.

        Returns:
            True if opening the passage between og and nxt would create a
            3x3 open area, which the subject forbids. False otherwise.
        """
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
        """Return the cells that draw the '42' pattern, centred in the grid.

        Returns:
            A set of (x, y) cells. Empty if the maze is too small
            (width <= 7 or height <= 5).
        """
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
        """Carve a perfect maze with a randomised depth-first search.

        This is the recursive backtracker algorithm. It starts at entry and
        never carves into the cells of the '42' pattern.

        Args:
            rng: Random generator used to pick the next cell.
        """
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
        """Remove dead ends by opening extra walls, so the maze has loops.

        Repeats until no more walls can be opened. The cells of the '42'
        pattern and any opening that would create a 3x3 area are skipped.

        Args:
            rng: Random generator used to pick which wall to open.
        """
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
        """Find the shortest path from entry to exit.

        Uses breadth-first search (BFS).

        Returns:
            The list of cells from entry to exit, both included. Empty if
            there is no path.
        """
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
        """Generate the maze: carve it, then braid it if it is not perfect.

        Args:
            rng: Random generator used by the carving and braiding steps.
        """
        self.rbt(rng)
        if not self.perfect:
            self.braid(rng)

    def solve(self) -> list[tuple[int, int]]:
        """Return the shortest path from entry to exit.

        Returns:
            The list of cells from entry to exit, both included.
        """
        return self.breadth_first_search()
