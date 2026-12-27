from libs import *
from intcode import IntCode
import sys

# Parse input

program = [int(n) for n in read("input").split(",")]

if read.from_example:
    print_error("No example for this day.")
    sys.exit(0)

# Part 1


def intersections(g: Grid):
    return [
        p
        for p in g
        if g[p] == "#" and all(g.get(p + d, ".") == "#" for d in Point.UDLR.values())
    ]


def sum_alignment_parameters(program):
    disp = "".join(chr(n) for n in IntCode(program).runner()).splitlines()
    return sum(p.x * p.y for p in intersections(Grid(disp)))


part_one(sum_alignment_parameters(program))

# Part 2


def find_corners(g: Grid):
    c = set()
    for p0 in g:
        if g[p0] != "#":
            continue
        n = {d: g[p0 + p] for d, p in Point.UDLR.items() if g.get(p0 + p, ".") != "."}
        if len(n) % 2 == 1 or len(n) == 4:
            c.add(p0)
        else:
            if not (("^" in n and "v" in n) or ("<" in n and ">" in n)):
                c.add(p0)
    return c


def walk(g: Grid, start: Point, dir: Point, size: int, corners: set[Point], before):
    if g.get(start + dir, ".") != "#":
        return []

    p0 = []
    i = 1
    while g.get(start + i * dir, ".") == "#":
        if start + i * dir not in corners:
            i += 1
            continue
        s = start + i * dir
        if i == size:
            p0.append(before + [i])
            break
        p0.extend(
            walk(g, s, dir.rotate(-90), size - i, corners - {s}, before + [i, "L"])
        )
        p0.extend(
            walk(g, s, dir.rotate(90), size - i, corners - {s}, before + [i, "R"])
        )
        i += 1

    return p0


def paths(g: Grid):
    start = flatten(g.find_all(d) for d in Point.UDLR)[0]
    dir = Point.UDLR[g[start]]
    psize = g.count("#") + len(intersections(g))
    corners = find_corners(g)

    return (
        walk(g, start, dir, psize, corners, [])
        + walk(g, start, dir.rotate(-90), psize, corners, ["L"])
        + walk(g, start, dir.rotate(90), psize, corners, ["R"])
    )


def smallest_path(g):
    return min(paths(g), key=lambda p: len(p))


def find_routine(path):
    path = [f"{a},{b}" for a, b in batched(path, 2)]
    for i in range(1, 20):
        a = path[:i]
        if sum(len(h) for h in a) + i - 1 > 20:
            break
        visited = set(range(i))
        for v in range(i, len(path)):
            if v in visited:
                continue
            if path[v : v + i] == a:
                visited |= set(range(v, v + i))
        b_idx = min(set(range(len(path))) - visited)
        for j in range(1, 20):
            if len(set(range(b_idx, b_idx + j)) - visited) < j:
                break
            b = path[b_idx : b_idx + j]
            visited2 = visited | set(range(b_idx, b_idx + j))
            if sum(len(h) for h in b) + j - 1 > 20:
                break
            for v in range(b_idx + j, len(path)):
                if v in visited2:
                    continue
                if len(set(range(v, v + j)) - visited2) < j:
                    continue
                if path[v : v + j] == b:
                    visited2 |= set(range(v, v + j))
            c_idx = min(set(range(len(path))) - visited2)
            c_size = 0
            while c_idx + c_size not in visited2:
                c_size += 1
            c = path[c_idx : c_idx + c_size]
            visited2 |= set(range(c_idx, c_idx + c_size))
            if sum(len(h) for h in c) + c_size - 1 > 20:
                continue
            for v in range(c_idx + c_size, len(path)):
                if v in visited2:
                    continue
                if len(set(range(v, v + c_size)) - visited2) < c_size:
                    continue
                if path[v : v + c_size] == c:
                    visited2 |= set(range(v, v + c_size))
            if len(visited2) != len(path):
                continue
            v = 0
            routine = []
            while v < len(path):
                if path[v : v + len(a)] == a:
                    routine.append("A")
                    v += len(a)
                    continue
                if path[v : v + len(b)] == b:
                    routine.append("B")
                    v += len(b)
                    continue
                if path[v : v + len(c)] == c:
                    routine.append("C")
                    v += len(c)
                    continue
                print_error("WRONG")
            if len(routine) > 10:
                continue
            return tuple(",".join(h) for h in (routine, a, b, c))


class VacuumRobot:
    def __init__(self):
        self.collected_dust = None
        self.disp = ""

    def start(self, mode=1):
        ic = IntCode(program, iter(self))
        ic.program[0] = mode

        acquire_map = True
        conversation = "_Received_\n\n"

        for v in ic.runner():
            if acquire_map and chr(v) == "\n" and self.disp[-1] == "\n":
                acquire_map = False
                continue
            if acquire_map == True:
                self.disp += chr(v)
            elif v < 256:
                conversation += chr(v)
            else:
                self.collected_dust = v

        # preview(conversation.splitlines())
        return self

    def __iter__(self):
        grid = Grid(self.disp.splitlines())
        # preview(grid)
        instructions = find_routine(smallest_path(grid))
        for instr in instructions:
            yield from [ord(c) for c in instr]
            yield ord("\n")
        yield ord("n")
        yield ord("\n")


part_two(VacuumRobot().start(2).collected_dust)
