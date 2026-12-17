# Frontier by Longest Road: Zero/One Deque, Dial Buckets, C Heap

[![make.fun competition](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![rank](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/linjiangyu52-coder/makefun-road-networks-p421-r2/rank.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![reward](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/linjiangyu52-coder/makefun-road-networks-p421-r2/reward.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)

A fast Python solver for the
[make.fun competition](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
"32 Road Networks: Fastest Python Shortest Paths": up to 32 directed
weighted maps, each answered with the count of nodes reachable from
the nearest hub and the sum of their shortest distances.

`main.py` reads the single `/input/<id>.in` file and writes
`/output/<id>.out` (the `MAKEFUN_INPUT_DIR` / `MAKEFUN_OUTPUT_DIR`
variables override those directories for local grading; with no input
file mounted it answers the brief's stdin sample on stdout).

How it stays fast:

- one bulk parse of every integer in the file, adjacency built from
  strided slices, roads packed into single ints (`target << 20 |
  length`), self-loops and roads into a hub dropped;
- the frontier is chosen by the longest road actually present:
  all-zero maps collapse to a reachability walk, 0/1 maps run a
  double-ended queue, short-road maps run a bucketed Dial frontier
  whose heap holds only distinct distances, and long-road maps run a
  packed-integer binary heap (`distance << 13 | node`);
- only C accelerator modules are imported (`_heapq`, `_collections`),
  so no Python standard-library module is compiled per run.

Run the brief's sample with:

```sh
printf '1\n5 6 2\n0 3\n0 1 4\n1 2 2\n3 2 1\n2 4 5\n0 4 10\n3 1 10\n' | python3 main.py
# 5 11
```
