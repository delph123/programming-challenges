from libs import *

# Parse input

regions = [Grid(r.splitlines()) for r in read("example").split("\n\n")]

# Part 1


class RobotAStar(AStar):
    def __init__(self, region):
        super().__init__(visit_closed=False, debug=False)
        self.region = region

    def heuristic_cost_estimate(self, current, cost, goal=None):
        return cost + current.manhattan(goal)

    def neighbors(self, node):
        return [node + d for d in Point.UDLR.values() if self.region[node + d] != "#"]


def shortest_path_multi(region: Grid):
    robotastar = RobotAStar(region)
    return sum(
        robotastar.solve(start, end).cost()
        for (start, end) in zip(
            sorted(region.find_all("@"), key=attrgetter("x")),
            sorted(region.find_all("S"), key=attrgetter("x")),
        )
    )


part_one(prod(shortest_path_multi(r) for r in regions))

# Part 2


class BroadcastAStar(AStar):
    def __init__(self, region):
        super().__init__(visit_closed=False, debug=False)
        self.region = region
        self.robotastar = RobotAStar(region)

    @cache
    def heuristic_estimate(self, start, end):
        return self.robotastar.solve(start, end).cost()

    def heuristic_cost_estimate(self, robots, cost, goals=None):
        h = max(self.heuristic_estimate(r, g) for (r, g) in zip(robots, goals))
        return cost + h

    def neighbors(self, robots):
        for d in Point.UDLR.values():
            yield tuple(r + d if self.region[r + d] != "#" else r for r in robots)


def shortest_path_broadcast(region: Grid):
    return (
        BroadcastAStar(region)
        .solve(
            tuple(sorted(region.find_all("@"), key=attrgetter("x"))),
            tuple(sorted(region.find_all("S"), key=attrgetter("x"))),
        )
        .cost()
    )


# It takes time but it WILL find the answer :)
part_two(prod(shortest_path_broadcast(r) for r in regions))
