from libs import *

# Parse input

matcher = create_matcher([("pos=<{int},{int},{int}>, r={int}", ((0, 1, 2), 3))])

nanobots = [matcher(l) for l in read_lines("i")]

# Part 1


def in_range(nanobot, point):
    (x, y, z), r = nanobot
    (a, b, c) = point
    return abs(x - a) + abs(y - b) + abs(z - c) <= r


strongest_nanobot = max(nanobots, key=itemgetter(1))
part_one(sum([in_range(strongest_nanobot, p) for p, _ in nanobots]))

# Part 2

part_two(len(nanobots))
