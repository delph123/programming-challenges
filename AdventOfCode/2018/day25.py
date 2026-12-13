from libs import *

# Parse input

coordinates = [l.split(",") for l in read_lines("example")]
coordinates = [tuple(int(n) for n in c) for c in coordinates]

# Part 1


def manhattan(x, y):
    return sum(abs(a - b) for a, b in zip(x, y))


def neighboring_points(p):
    return [c for c in coordinates if manhattan(p, c) <= 3]


part_one(len(list(group_adjacent(coordinates, neighboring_points))))
