"""Write the generated maze and its solution to a text file.

The file holds the grid as hexadecimal digits (one row per line), a blank
line, the entry and exit coordinates, and the solution as a string of
direction letters (N, E, S, W).
"""

from mazegen import moves

print_moves = {
    1: "N",
    2: "E",
    4: "S",
    8: "W"
}


class OutputError(Exception):
    """Raised when the output file cannot be written."""

    def __init__(self, message: str = "Output error!") -> None:
        super().__init__(message)


def get_path(path: list[tuple[int, int]]) -> str:
    """Convert a list of cells into a string of direction letters.

    Each pair of consecutive cells is one step. The letter is the
    direction of the move from the first cell to the second one.

    Args:
        path: Cells from entry to exit, both included.

    Returns:
        One letter (N, E, S or W) per step. Empty if path has fewer than
        two cells.
    """
    i = 0
    str_path = ""
    for i in range(len(path) - 1):
        x = path[i][0] - path[i + 1][0]
        y = path[i][1] - path[i + 1][1]
        str_path += print_moves[moves[(x, y)][0]]
    return str_path


def write_output(
    grid: list[list[int]],
    file_path: str,
    entry: tuple[int, int],
    exit: tuple[int, int],
    path: list[tuple[int, int]]
) -> None:
    """Write the maze grid, entry, exit and solution to a file.

    Args:
        grid: Wall bitmasks, one list per row.
        file_path: Path of the file to write. It is overwritten.
        entry: (x, y) coordinates of the entry cell.
        exit: (x, y) coordinates of the exit cell.
        path: Cells from entry to exit, used to build the direction string.

    Raises:
        OutputError: If the file cannot be opened or written.
    """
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
        raise OutputError(f"Error opening output file: {e}") from e
