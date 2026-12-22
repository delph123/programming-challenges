from libs import *

# Parse input

masses = [int(n) for n in read_lines("example")]

# Part 1


def fuel(m):
    return m // 3 - 2


part_one(sum(fuel(m) for m in masses))

# Part 2


def fuel_p2(m):
    r = fuel(m)
    if r <= 0:
        return 0
    return r + fuel_p2(r)


part_two(sum(fuel_p2(m) for m in masses))
