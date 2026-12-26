from libs import *
from intcode import IntCode
import sys

# Parse input

program = [int(n) for n in read("input").split(",")]

if read.from_example:
    print_error("No example for this day.")
    sys.exit(0)

UDLR = {
    1: Point.UDLR["^"],
    2: Point.UDLR["v"],
    3: Point.UDLR["<"],
    4: Point.UDLR[">"],
}

REVERSED_UDLR = reversed_mapping(UDLR)

WALL = -1

# Part 1


class RobotAStar(AStar):
    def __init__(self, visited):
        super().__init__(visit_closed=False)
        self.visited = visited

    def neighbors(self, node):
        return [
            node + d for d in UDLR.values() if self.visited.get(node + d, 0) != WALL
        ]

    def heuristic_cost_estimate(self, current, cost, goal=None):
        return cost + current.manhattan(goal)


class Robot:
    def __init__(self):
        self.visited = {Point.ZERO: 0}
        self.neighbours = {Point.ZERO + d: 1 for d in UDLR.values()}
        self.runner = IntCode(program, self).runner()
        self.shortest_path = RobotAStar(self.visited)
        self.pos = Point.ZERO

    def explore(self, oxygen_only=False):
        while self.neighbours:
            target, _ = min(self.neighbours.items(), key=itemgetter(1))
            path = self.shortest_path.solve(self.pos, target).path()
            for a, b in pairwise(path):
                self.dir = REVERSED_UDLR[b - a]
                s = next(self.runner)
                if b in self.visited:
                    self.pos = b
                    continue

                dist = self.neighbours.pop(b)
                if s == 0:
                    self.visited[b] = WALL
                    break

                self.pos = b
                self.visited[self.pos] = dist

                if s == 2:
                    self.oxygen = self.pos
                    if oxygen_only:
                        return self

                self.neighbours |= {
                    self.pos + d: dist + 1
                    for d in UDLR.values()
                    if (self.pos + d) not in self.visited
                    and (self.pos + d) not in self.neighbours
                }
        return self

    def dist_oxygen(self):
        return self.visited[self.oxygen]

    def fill_oxygen(self):
        return len(group_by_distance(self.shortest_path.neighbors, self.oxygen)) - 1

    def __iter__(self):
        return self

    def __next__(self):
        return self.dir


part_one(Robot().explore(oxygen_only=True).dist_oxygen())

# Part 2

part_two(Robot().explore().fill_oxygen())
