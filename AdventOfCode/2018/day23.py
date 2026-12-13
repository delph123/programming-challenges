from libs import *
import heapq

# Parse input

matcher = create_matcher([("pos=<{int},{int},{int}>, r={int}", ((0, 1, 2), 3))])

nanobots = read("example").split("\n\n")
if not read.from_example:
    nanobots.append(nanobots[0])

nanobots_p0 = [matcher(l) for l in nanobots[0].splitlines()]
nanobots_p1 = [matcher(l) for l in nanobots[1].splitlines()]

# Part 1


def in_range(nanobot, point):
    (x, y, z), r = nanobot
    a, b, c = point
    return abs(x - a) + abs(y - b) + abs(z - c) <= r


def nanobots_in_range_of_strongest(nanobots):
    strongest_nanobot = max(nanobots, key=itemgetter(1))
    return [n for n in nanobots_p0 if in_range(strongest_nanobot, n[0])]


part_one(len(nanobots_in_range_of_strongest(nanobots_p0)))

# Part 2


@total_ordering
class Box:
    def __init__(self, lo, hi):
        self.lo = lo
        self.hi = hi
        self.r = -self.bots_in_range()

    def dist(self, pos):
        x, y, z = pos
        (lx, ly, lz), (hx, hy, hz) = self.lo, self.hi
        dx = 0 if lx <= x <= hx else min(abs(x - lx), abs(x - hx))
        dy = 0 if ly <= y <= hy else min(abs(y - ly), abs(y - hy))
        dz = 0 if lz <= z <= hz else min(abs(z - lz), abs(z - hz))
        return dx + dy + dz

    def bots_in_range(self):
        return sum(self.dist(pos) <= r for pos, r in nanobots_p1)

    def split(self):
        (lx, ly, lz), (hx, hy, hz) = self.lo, self.hi
        mx, my, mz = (lx + hx) // 2, (ly + hy) // 2, (lz + hz) // 2
        boxes = [Box((lx, ly, lz), (mx, my, mz))]
        if mx < hx:
            boxes.append(Box((mx + 1, ly, lz), (hx, my, mz)))
        if my < hy:
            boxes.append(Box((lx, my + 1, lz), (mx, hy, mz)))
            if mx < hx:
                boxes.append(Box((mx + 1, my + 1, lz), (hx, hy, mz)))
        if mz < hz:
            boxes.append(Box((lx, ly, mz + 1), (mx, my, hz)))
            if mx < hx:
                boxes.append(Box((mx + 1, ly, mz + 1), (hx, my, hz)))
            if my < hy:
                boxes.append(Box((lx, my + 1, mz + 1), (mx, hy, hz)))
                if mx < hx:
                    boxes.append(Box((mx + 1, my + 1, mz + 1), (hx, hy, hz)))
        return boxes

    def size(self):
        (lx, ly, lz), (hx, hy, hz) = self.lo, self.hi
        return (hx - lx + 1) * (hy - ly + 1) * (hz - lz + 1)

    def __lt__(self, other):
        return self.r < other.r or (
            self.r == other.r and self.dist((0, 0, 0)) < other.dist((0, 0, 0))
        )

    def __str__(self):
        return str((tuple(zip(self.lo, self.hi)), self.r))


def best_position(nanobots):
    lo = tuple(min(pos[i] for pos, _ in nanobots) for i in range(3))
    hi = tuple(max(pos[i] for pos, _ in nanobots) for i in range(3))
    queue = [Box(lo, hi)]
    while queue:
        box = heapq.heappop(queue)
        # if the best box has size 1, we've found the best spot
        if box.lo == box.hi:
            return box.lo
        # split box
        for b in box.split():
            heapq.heappush(queue, b)


part_two(sum(best_position(nanobots_p1)))
