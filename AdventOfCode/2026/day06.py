from libs import *

# Parse input

lights_connections = [l.split("-") for l in read_lines("example")]
lights_connections = Graph.undirected(
    {int(a): {int(n) for n in b.split(",")} for (a, b) in lights_connections}
)


# Part 1


def build_puzzle(pieces: Graph):
    size = int(sqrt(len(pieces.nodes())))
    p = Grid.of_size(size, size).fill(-1)
    p[Point.ZERO] = next(
        n for (n, edges) in pieces.neighbors_map.items() if len(edges) == 2
    )
    p[Point(1, 0)] = next(iter(pieces[p[Point.ZERO]]))
    remaining = set(pieces.nodes()) - {p[Point.ZERO], p[Point(1, 0)]}
    for y in range(size):
        for x in range(size):
            if (p[Point(x, y)]) != -1:
                continue
            candidates = set(remaining)
            if x > 0:
                candidates &= pieces[p[Point(x - 1, y)]]
            if y > 0:
                candidates &= pieces[p[Point(x, y - 1)]]
            if x == 0 or y == 0:
                # We are in a border, we can exclude non-border pieces
                p[Point(x, y)] = next(c for c in candidates if len(pieces[c]) != 4)
            else:
                # There will always be a single candidate remaining
                p[Point(x, y)] = next(iter(candidates))
            remaining.remove(p[Point(x, y)])
    return p


puzzle = build_puzzle(lights_connections)

part_one(puzzle[Point(puzzle.size()) // 2])

# Part 2

if read.from_example:
    known_positions = {1: Point(11, 20), 2: Point(10, 22), 3: Point(12, 20)}
    position_to_find = 7
else:
    known_positions = {1: Point(47, 30), 2: Point(29, 59), 3: Point(56, 35)}
    position_to_find = 2026


def find_position(puzzle):
    offset = None
    for id, p in known_positions.items():
        if offset is None:
            offset = p - puzzle.index(id)
        elif puzzle.index(id) + offset != p:
            offset = None
            break
    if offset:
        return offset + puzzle.index(position_to_find)


def find_rotation_and_position():
    for i in range(4):
        pos = find_position(puzzle.rotate(i))
        if pos:
            return pos
    for i in range(4):
        pos = find_position(puzzle.hflip().rotate(i))
        if pos:
            return pos


part_two(find_rotation_and_position())
