*This project has been created as part of the 42 curriculum by nbaz-sil, asousa-p.*


# A-Maze-Ing

## Description

#### A-Maze-ing is an implementation of a maze generator in Python that takes a configuration file, generates a maze, possibly perfect (with a single path between entrance and exit), and writes it to a file using a hexadecimal wall representation, while also providing a visual representation of the maze.

## Instructions

```
make install      # install VENV and dependencies
make run          # run the program with config.txt
make debug        # run the program in the debugger
make lint         # flake8 & mypy with subject flags
make lint-strict  # flake8 & mypy --strict
make clean        # remove __pycache__ & .mypy_cache
```


### After running "python3 a_maze_ing.py config.txt" our menu will display 4 options:

```
1. Re-generate a new maze (with a new random seed)
2. Show / Hide the shortest path (from the entry to the exit)
3. Rotate the wall colours
4. Quit
```

## Configuration file

| Key | Meaning | Example |
|---|---|---|
| `WIDTH` | Number of columns (whole number, at least 1) | `WIDTH=20` |
| `HEIGHT` | Number of rows (whole number, at least 1) | `HEIGHT=15` |
| `ENTRY` | Entry cell as `x,y` (inside the maze) | `ENTRY=0,0` |
| `EXIT` | Exit cell as `x,y` (must be different from `ENTRY`) | `EXIT=19,14` |
| `OUTPUT_FILE` | File the maze is written to | `OUTPUT_FILE=maze.txt` |
| `PERFECT` | `True` for a perfect maze, `False` for a maze with loops | `PERFECT=True` |
| `SEED` | *(optional)* A whole number, setting the same seed displays the same maze. Default `42` | `SEED=42` |


Example of `config.txt`:

```
WIDTH=20
HEIGHT=15
ENTRY=0,0
EXIT=19,14
OUTPUT_FILE=maze.txt
PERFECT=True
SEED=42
```


## Maze Algorithms

For the maze, we choose to use both DFS and BFS. (why?)

### DFS - Depth First Search

DFS is an algorithm used to traverse or search tree and graph structures.

 It starts from an initial cell and explores as far as possible along each branch before backtracking.
 
It uses a stack to keep track of visited cells and to support backtracking during maze generation.

In our case, the DfS will be the constructor. The Maze starts with a full grid, and this algorithm chooses a random walll, breakes it, and goes throught it.

When it gets to a dead end, it goes back to the last valid path, and chooses the other way.

At the end, the whole maze was properly explored and the walls are now a path for our BFS to go throught.

### BFS - Breadth First Search

BFS is an algorithm used for searching tree or graph structures level by level.

It starts from a root cell and explores all neighboring cells at the current depth before moving to the next level.

It uses a queue to track discovered but not yet explored cells.

When it finally reaches its end destination, it just goes back to the fastest path back home, since it explores one level at a time, it will always be the fastest path to be found.

## MazeGenerator reusable module info (!)

## no-ant's roles in this AMAZING project
our plan in the beggining, how it turned out, what worked better and what could be inproved

## Resources
section listing external references (documentation, tutorials, etc.) and AI usage
used, specifying for which tasks and which parts of the project. (did we use any tools?)

42 Community <3
