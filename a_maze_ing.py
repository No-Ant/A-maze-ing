"""Entry point of A-Maze-ing: a menu-driven maze viewer.

Run it with: python3 a_maze_ing.py config.txt
"""

from mazegen import MazeGenerator
from config_parser import ConfigError, get_values, validate_values
from output import OutputError, write_output
from display import Display
import sys
import os
import random


WHITE = "\033[47m  \033[0m"
GREEN = "\033[48;2;34;51;0m  \033[0m"
RED = "\033[48;2;87;0;0m  \033[0m"
BLUE = "\033[48;2;0;0;87m  \033[0m"
PURPLE = "\033[48;2;66;0;66m  \033[0m"

WALL_PALETTE: list[str] = [WHITE, RED, GREEN, PURPLE, BLUE]


def colors_for(wall: str) -> list[str]:
    """Return the colours for the walls, entry, exit and path.

    The entry, exit and path colours are chosen so they differ from the
    wall colour.

    Args:
        wall: ANSI colour used for the walls.

    Returns:
        A list [wall, entry, exit, path] of ANSI colour strings.
    """

    entry = BLUE if wall == RED else RED
    exit_color = PURPLE if wall == GREEN else GREEN
    path = BLUE if wall == WHITE else WHITE
    return [wall, entry, exit_color, path]


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Error: Please run with 'python3 a_maze_ing.py config.txt'")
        sys.exit(1)

    try:
        settings = validate_values(get_values(sys.argv[1]))
    except ConfigError as e:
        print(e)
        sys.exit(1)
    width = settings["WIDTH"]
    height = settings["HEIGHT"]
    seed = settings.get("SEED", random.randint(0, 10**9))
    rng = random.Random(seed)

    show = Display(
        MazeGenerator(
            width,
            height,
            settings["ENTRY"],
            settings["EXIT"],
            settings["OUTPUT_FILE"],
            settings["PERFECT"],
            seed
        )
    )
    if show.maze.entry in show.maze.ft_symbol() or \
            show.maze.exit in show.maze.ft_symbol():
        print("Error: ENTRY and EXIT must not be inside the '42' pattern")
        sys.exit(1)

    path = show.get_path(rng)
    try:
        write_output(
            show.maze.grid,
            settings["OUTPUT_FILE"],
            show.maze.entry,
            show.maze.exit,
            path
        )
    except OutputError as e:
        print(e)
        sys.exit(1)
    CURR_DECISION = 0
    wall_index = 0

    while True:
        os.system("clear")
        print("=== A-Maze-ing ===")
        current_colors = colors_for(WALL_PALETTE[wall_index])
        show.display_maze(current_colors, path if CURR_DECISION == 2 else None)
        if not show.maze.ft_symbol():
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
            show = Display(
                MazeGenerator(
                    width,
                    height,
                    settings["ENTRY"],
                    settings["EXIT"],
                    settings["OUTPUT_FILE"],
                    settings["PERFECT"],
                    seed
                )
            )
            path = show.get_path(rng)
            try:
                write_output(
                    show.maze.grid,
                    settings["OUTPUT_FILE"],
                    show.maze.entry,
                    show.maze.exit,
                    path
                )
            except OutputError as e:
                print(e)
                sys.exit(1)
            CURR_DECISION = 0
        elif next_decision == 2:
            CURR_DECISION = 0 if CURR_DECISION == 2 else 2
        elif next_decision == 3:
            wall_index = (wall_index + 1) % len(WALL_PALETTE)
        elif next_decision == 4:
            os.system("clear")
            break
