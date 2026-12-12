# 64-Maze Blitz solver

[![make.fun](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/Hoshine-yosa/maze64-blitz-20261212/rank.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/leaderboard)
[![reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/Hoshine-yosa/maze64-blitz-20261212/reward.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

Python 3.13 entry (`main.py`, standard library only). Reads the batch of
mazes from `/input/<id>.in` and writes one answer per maze to
`/output/<id>.out`.

Approach: bitset BFS. Each maze becomes one big integer with one bit per
cell and a padded wall column on both sides, so expanding a whole BFS layer
is a few C-level big-int shifts and ANDs instead of per-cell Python work.
