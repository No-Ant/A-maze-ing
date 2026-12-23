*This project has been created as part of the 42 curriculum by nbaz-sil, asousa-p.*


# A-Maze-Ing

## Description

#### A-Maze-ing is an implementation of a maze generator in Python that takes a configuration file, generates a maze, possibly perfect (with a single path between entrance and exit), and writes it to a file using a hexadecimal wall representation, while also providing a visual representation of the maze.

## Instructions

```
make install      # install VENV and dependencies
make run          # run the program with config.txt
make debug        # run the program in the debugger
make build        # build the mazegen package
make lint         # flake8 & mypy with subject flags
make clean        # remove __pycache__ & .mypy_cache
make fclan        # same as clean, removes venv
```


 After running `python3 a_maze_ing.py config.txt` or `make run` our menu will display 4 options:

```
1. Re-generate a new maze (with a new random seed)
2. Show / Hide the shortest path (from the entry to the exit)
3. Rotate the wall colours
4. Quit
```

## Configuration file

| Key | Meaning | Example |
|---|---|---|
| `WIDTH` | Number of columns (whole number, at least 3) | `WIDTH=20` |
| `HEIGHT` | Number of rows (whole number, at least 3) | `HEIGHT=20` |
| `ENTRY` | Entry cell as `x,y` (inside the maze) | `ENTRY=0,0` |
| `EXIT` | Exit cell as `x,y` (must be different from `ENTRY`) | `EXIT=19,19` |
| `OUTPUT_FILE` | File the maze is written to | `OUTPUT_FILE=maze.txt` |
| `PERFECT` | `True` for a perfect maze, `False` for a braided maze | `PERFECT=True` |
| `SEED` | *(optional)* A whole number, setting the same seed displays the same sequence of mazes. Default `42` | `SEED=42` |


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

For the maze, we choose to use both Depth First Search and Breadth first search.

**Why this algorithm:**

- It always produces a **PERFECT** maze: every cell is reachable and there is
  exactly one path between the two cells.
- It is short, easy to explain and easy to test.
- It makes long, winding corridors, which emulate a classic maze.
- The 42 cells are set to "visited" at the start, so the
  digging goes around them and they stay fully closed.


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

### Perfect=False : Braid method

A Perfect maze is always generated first so that every cell is connected.

Then every dead end (a cell with only one open side) gets one more wall opened, with the braid method.


This creates loops and leaves no dead ends, just like a pac-man style maze. 

The limits of the maze and the 42 symbol stays untouched.


## Reusable module (mazegen)

The maze generation lives in a single class, `MazeGenerator`, inside `mazegen`. It can be reused in another project, tho it does not have a visual format, the maze can still be solved using only the class.

### Install

A built package is at the root of this repository
(`mazegen-0.1.0-py3-none-any.whl`):

```
pip install mazegen-1.0.0-py3-none-any.whl
```

### Use

```python
from mazegen import MazeGenerator
from random import Random

# 1. Create a generator: choose the size, coordinates of entry and exit,perfect mode, and seed
maze = MazeGenerator(
    width=42,
    height=42,
    entry=1,1,
    exit=41,41,
    output_file=outputfile.txt
    perfect=True
    seed=42
    )

# 2. Builds the maze
maze.generate(self, Random(self.seed))

# 4. Get a solution: the shortest path from entry to exit
print(maze.solve())  #returns a list os tuples
```

What you get:

| You write | What it does |
|---|---|
| `MazeGenerator` | Creates an empty maze where every wall is closed. |
| `generate(Random(self.seed))` | Builds the maze. |
| `solve()` | The shortest path as a list of tuples |


## Team and project management

### Roles

- *asousa-p*: maze generation and solving (`mazegen.py`), config file
  parsing and validation, output file, Makefile, packaging.

- *nbaz-sil*: Classes, terminal display: path drawing; menu loop. Readme, cleanup and polish).

### Planning and how it evolved: what worked and what didn't, improvements

our plan in the beggining was pretty straightfoward: asousa-p would do the parsing and Perfect=True, nbaz-sil would do the Perfect=false and the display.Half Half.

but noah(me) is a dumbass with ADHD and everything somehow turned into a snowball by the end of the milestone so I got the display and the polishing part, he did the rest pretty easily (parsing, algorithns and the output file)

what worked: even with all of the work accumulating, I (noah) didnt feel preassured or stressed by my collegue, Antonio made sure we kept a good pace, even if it meant he had to move it by himself, and I really appreciate the consideration and effort

how we could do better: planning, acting on it and improving the plan every week. we took a long time to start moving on the project, so when we finally did it we realised the depth of what we had yet to do

## Resources


- [Maze generation algorithm (Wikipedia)](https://en.wikipedia.org/wiki/Maze_generation_algorithm)
- [Breadth-first search (Wikipedia)](https://en.wikipedia.org/wiki/Breadth-first_search)

- 42 Community <3

- AI was used mostly to help with understanding of Makefile usage in python, the uv package manager,

  debbuging (when we couldn´t suffer no more) and writing proper docstrings.

- All implementations, testing and final code decisions were completed manually.