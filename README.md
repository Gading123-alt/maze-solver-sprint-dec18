[![make.fun · u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![rank](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/Gading123-alt/maze-solver-sprint-dec18/rank.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![reward](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/Gading123-alt/maze-solver-sprint-dec18/reward.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)

# Maze Solver Sprint

Fastest Python 3.13 maze shortest-path solver for the
[make.fun bounty](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447).

`main.py` reads the mazes from `/input/<id>.in` (or `$MAKEFUN_INPUT_DIR`) and
writes one shortest-path length per maze to `/output/<id>.out`
(or `$MAKEFUN_OUTPUT_DIR`), `-1` when the exit is unreachable.

## How it works

- The file is read as bytes and split into mazes on blank lines; each maze is
  padded with a wall row above and below, and its newline column acts as a
  wall, so no move can wrap around an edge.
- Search starts as a bidirectional breadth-first search over a byte grid,
  always expanding the smaller frontier — ideal for corridors, perfect
  mazes, and trapped starts, where the frontier stays tiny.
- When the frontier grows large relative to the grid, the search converts to
  whole-grid bitsets held in Python integers: one level of expansion is a
  handful of big-integer shifts and masks done in C, which wins on open,
  random-wall, and lattice grids.
- If the bitset frontier collapses or becomes very lopsided (a long corridor
  tail, a trap), it converts back to the byte grid and finishes there.

Verified byte-exact against the three public examples and fuzzed against a
plain reference BFS on thousands of random mazes (single row/column,
adjacent start/exit, unreachable exits, dense and open grids).
