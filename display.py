from mazegen import MazeGenerator, E, S
import random


class Display():
    def __init__(self, maze: MazeGenerator) -> None:
        self.maze = maze

    def get_path(self, rng: random.Random) -> list[tuple[int, int]]:
        self.maze.rbt(rng)
        if not self.maze.perfect:
            self.maze.braid(rng)
        return self.maze.breadth_first_search()

    def display_cells(self) -> list[list[int]]:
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

    def display_path(self, path: list[tuple[int, int]]) -> set[tuple[int, int]]:
        tiles: set[tuple[int, int]] = set()
        for (x1, y1), (x2, y2) in zip(path, path[1:]):
            tiles.add((2 * x1 + 1, 2 * y1 + 1))              # casa da célula de origem
            tiles.add((2 * x2 + 1, 2 * y2 + 1))              # casa da célula de destino
            tiles.add((x1 + x2 + 1, y1 + y2 + 1))            # casa entre as duas (a passagem)
        return tiles

    def display_maze(self, colors: list[str], path: str = "") -> None:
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
