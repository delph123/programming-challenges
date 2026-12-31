from libs import *

# Parse input

grid = read_grid("example")

# Part 1


def next_grid(g: Grid):
    g2 = g.copy()
    for p, v in g2.items():
        if v == "#":
            if sum(g.get(p + d, ".") == "#" for d in Point.UDLR.values()) != 1:
                g2[p] = "."
        else:
            if 0 < sum(g.get(p + d, ".") == "#" for d in Point.UDLR.values()) < 3:
                g2[p] = "#"
    return g2


def find_repeated_pattern(grid: Grid):
    visited = set()
    g = grid
    while (p := "".join(flatten(g.content))) not in visited:
        visited.add(p)
        g = next_grid(g)
    return g


def biodiversity_rating(g: Grid):
    size, _ = g.size()
    return sum(2 ** (p.x + size * p.y) for p, v in g.items() if v == "#")


part_one(biodiversity_rating(find_repeated_pattern(grid)))

# Part 2


def count_adjacent_bugs(grid_layers: list[Grid], p: Point, level: int):
    g = grid_layers[level]
    b = sum(g.get(p + d, ".") == "#" for d in Point.UDLR.values())
    d = next((d for d in Point.UDLR.values() if g.get(p + d, ".") == "?"), None)
    if d and level + 1 < len(grid_layers):
        g2 = grid_layers[level + 1]
        if d.x == 0:
            b += sum(g2[Point(x, 0 if d.y == 1 else 4)] == "#" for x in range(5))
        else:
            b += sum(g2[Point(0 if d.x == 1 else 4, y)] == "#" for y in range(5))
    if level > 0:
        for d in Point.UDLR.values():
            if p + d not in g and grid_layers[level - 1][Point(2, 2) + d] == "#":
                b += 1
    return b


def next_grid_p2(grid_layers: list[Grid]):
    gl = grid_layers[:]
    if gl[0].count("#") > 0:
        gl.insert(0, Grid.of_size(5, 5).fill("."))
    if gl[-1].count("#") > 0:
        gl.append(Grid.of_size(5, 5).fill("."))
    for g in gl:
        g[Point(2, 2)] = "?"

    gl2 = [g.copy() for g in gl]

    for i, g2 in enumerate(gl2):
        for p, v in g2.items():
            if v == "#":
                if count_adjacent_bugs(gl, p, i) != 1:
                    g2[p] = "."
            elif v == ".":
                if 0 < count_adjacent_bugs(gl, p, i) < 3:
                    g2[p] = "#"
            else:
                pass
    return gl2


DURATION = 10 if read.from_example else 200
part_two(sum(g.count("#") for g in compose(DURATION * [next_grid_p2], [grid])))
