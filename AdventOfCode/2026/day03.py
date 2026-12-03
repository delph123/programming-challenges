from libs import *

# Parse input

forest = read_grid("example")

# Part 1


def count_squares(g: Grid):
    """
    Brute force for every point and every square size.
    """
    c = 0
    size_x, size_y = g.size()
    for p in g:
        if g[p] != "#":
            continue
        max_sq_size = min(size_x - p.x, size_y - p.y)
        for s in range(1, max_sq_size):
            if (
                g[p + Point(s, 0)] == "#"
                and g[p + Point(0, s)] == "#"
                and g[p + Point(s, s)] == "#"
            ):
                c += 1
    return c


part_one(count_squares(forest))

# Part 2


def count_rotated_squares(g: Grid):
    """
    Brute force again, for every point and every x and y size.
    _Is there a better way?_
    """
    c = 0
    size_x, size_y = g.size()
    for p in g:
        if g[p] != "#":
            continue
        for s_x in range(1, size_x - p.x):
            for s_y in range(size_y - p.y):
                if (
                    g.get(p + Point(s_x, s_y)) == "#"
                    and g.get(p + Point(s_x - s_y, s_y + s_x)) == "#"
                    and g.get(p + Point(-s_y, s_x)) == "#"
                ):
                    c += 1
    return c


part_two(count_rotated_squares(forest))
