"""Display the maze in the terminal,
with walls, entry, exit and path in colour."""

from mazegen import MazeGenerator, E, S
import random


class Display():
    """Render a MazeGenerator in the terminal using ANSI colour codes.

    Args:
        maze: The maze to display.
    """

    def __init__(self, maze: MazeGenerator) -> None:
        """Store the maze to be displayed."""

        self.maze = maze

    def get_path(self, rng: random.Random) -> list[tuple[int, int]]:
        """Generate the maze and return the shortest path from entry to exit.

        The maze is carved first. If it is not perfect, extra passages are
        opened (braiding).

        Args:
            rng: Random generator used by the generation steps.

        Returns:
            The list of cells from entry to exit, both included.
        """

        self.maze.rbt(rng)
        if not self.maze.perfect:
            self.maze.braid(rng)
        return self.maze.breadth_first_search()

    def display_cells(self) -> list[list[int]]:
        """Build the tile grid that represents the walls of the maze.

        Cells sit on odd tile coordinates and the passages between them on
        even ones. The grid is (2 * height + 1) rows by (2 * width + 1)
        columns.

        Returns:
            A 2D list where 1 is a wall tile and 0 is an open tile.
        """

        tiles = [
            [1 for i in range(2 * self.maze.width + 1)]
            for i in range(2 * self.maze.height + 1)
        ]
        for y in range(self.maze.height):
            for x in range(self.maze.width):
                tx, ty = 2 * x + 1, 2 * y + 1
                if self.maze.grid[y][x] == 15:
                    continue
                tiles[ty][tx] = 0
                if not self.maze.grid[y][x] & E:
                    tiles[ty][tx + 1] = 0
                if not self.maze.grid[y][x] & S:
                    tiles[ty + 1][tx] = 0
        return tiles

    def display_path(
        self,
        path: list[tuple[int, int]]
    ) -> set[tuple[int, int]]:
        """Return the set of tiles that make up the path.

        For each step, the tiles of both cells and the tile of the passage
        between them are added.

        Args:
            path: Cells from entry to exit.

        Returns:
            The (x, y) tile coordinates to highlight.
        """

        tiles: set[tuple[int, int]] = set()
        for (x1, y1), (x2, y2) in zip(path, path[1:]):
            tiles.add((2 * x1 + 1, 2 * y1 + 1))
            tiles.add((2 * x2 + 1, 2 * y2 + 1))
            tiles.add((x1 + x2 + 1, y1 + y2 + 1))
        return tiles

    def display_maze(
        self,
        colors: list[str],
        path: None | list[tuple[int, int]]
    ) -> None:
        """Print the maze to the terminal, one line per row of tiles.

        Args:
            colors: ANSI strings for [wall, entry, exit, path].
            path: Path to highlight. If empty, no path is highlighted.
        """

        tiles = self.display_cells()
        entry_tile = (2 * self.maze.entry[0] + 1, 2 * self.maze.entry[1] + 1)
        exit_tile = (2 * self.maze.exit[0] + 1, 2 * self.maze.exit[1] + 1)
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
