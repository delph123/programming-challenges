from libs import *

# Parse input

wires = [w.split(",") for w in read_lines("example")]
wires = [[(w[0], int(w[1:])) for w in wire] for wire in wires]

UDLR = {
    "U": Point.UDLR["^"],
    "D": Point.UDLR["v"],
    "L": Point.UDLR["<"],
    "R": Point.UDLR[">"],
}

# Part 1


def crossing(wires):
    visited = {}
    for i, wire in enumerate(wires):
        p = Point(0, 0)
        step = 0
        for d, s in wire:
            for _ in range(s):
                p += UDLR[d]
                step += 1
                visited.setdefault(p, defaultdict(list))[i].append(step)
    return {p: v for p, v in visited.items() if len(v) == len(wires)}


part_one(min(p.manhattan() for p in crossing(wires)))

# Part 2

part_two(min(min(v[0]) + min(v[1]) for v in crossing(wires).values()))
