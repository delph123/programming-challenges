from libs import *

# Parse input

rooms = [room.split("\n\n") for room in read("example").split("\n\n\n")]
rooms = [(t[6], Grid(r.splitlines()), Grid(m.splitlines())) for t, r, m in rooms]

# Part 1


class MundaneAStar(AStar):
    def __init__(self, grid):
        super().__init__(visit_closed=False, debug=False)
        self.grid = grid

    def heuristic_cost_estimate(self, current, cost, goal=None):
        return cost + current.manhattan(goal)

    def neighbors(self, node):
        return [
            node + d for d in Point.UDLR.values() if self.grid.get(node + d, "#") == "."
        ]


def mundane_shortest_path():
    mundane_map = {}

    for t, _, m in rooms:
        s = m.size()[0] // 2
        mundane_astar = MundaneAStar(m)
        mundane_map[t] = defaultdict(defaultdict)
        for a, b in combinations(Point.UDLR.values(), 2):
            sp = mundane_astar.solve(Point(s, s) + s * a, Point(s, s) + s * b)
            if sp:
                mundane_map[t][a][b] = sp.cost()
                mundane_map[t][b][a] = sp.cost()

    return mundane_map


class RecursiveAStar(AStar):
    def __init__(self, grid, rec_map):
        super().__init__(visit_closed=False, debug=False)
        self.size = grid.size()[0]
        self.grid = grid
        self.rec_map = rec_map

    def heuristic_cost_estimate(self, current, cost, goal=None):
        return cost + self.size * current[1].manhattan(goal[1])

    def cost_between(self, n1, n2):
        (d1, pos1), (d2, _) = (n1, n2)
        # +1 is to leave the previous room and enter the next
        return self.rec_map[self.grid[pos1]][-d1][d2] + 1

    def neighbors(self, node):
        d, pos = node
        # check we have not left the grid
        if pos not in self.grid:
            return []
        return [
            (d_out, pos + d_out) for d_out in self.rec_map[self.grid[pos]][-d].keys()
        ]

    def is_goal_reached(self, current, goal=None):
        # The goal is actually to exit the room (goal - direction)
        return current[1] == goal[1] - goal[0]


def recursive_shortest_path(steps):
    initial_map = mundane_shortest_path()

    for _ in range(steps + 1):
        recursive_map = {}
        for t, r, _ in rooms:
            s = r.size()[0] // 2
            recursive_astar = RecursiveAStar(r, initial_map)
            recursive_map[t] = defaultdict(defaultdict)

            # Thankfully the dataset was specially crafted so that only middle entrances
            # can be connected. Therefore, it's not necessary to search other entrances.
            for a, b in combinations(Point.UDLR.values(), 2):
                u, v = (-a, Point(s, s) + s * a), (-b, Point(s, s) + s * b)
                sp = recursive_astar.solve(u, v)
                if sp:
                    # -1 is because we actually exited the room (so we come back in)
                    recursive_map[t][a][b] = sp.cost() - 1
                    recursive_map[t][b][a] = sp.cost() - 1
        initial_map = recursive_map

    return initial_map


part_one(recursive_shortest_path(8)["T"][Point(-1, 0)][Point(1, 0)])
