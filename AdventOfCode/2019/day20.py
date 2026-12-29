from libs import *

# Parse input

donut_maze_p0, donut_maze_p1 = split_or_duplicate(read("example"), sep="\n\n\n")

donut_maze_p0 = Grid(donut_maze_p0.splitlines())
donut_maze_p1 = Grid(donut_maze_p1.splitlines())

# Part 1


def is_outer_portal(maze_size, p: Point):
    return p.x == 1 or p.y == 1 or p.x == maze_size.x - 2 or p.y == maze_size.y - 2


def portals(maze):
    ports = defaultdict(dict)
    is_outer = partial(is_outer_portal, Point(maze.size()))
    for p, v in maze.items():
        if v in "#. ":
            continue
        if any(maze.get(p + d, " ") == "." for d in Point.UDLR.values()):
            d = next(d for d in Point.UDLR.values() if maze.get(p + d, " ") == ".")
            name = maze[p - d] + v if d.dot(Point(1, 1)) > 0 else v + maze[p - d]
            ports[name]["outer" if is_outer(p) else "inner"] = (p, p + d)
    port_map = {
        l["outer"][0]: (l["inner"][1], -1) for l in ports.values() if len(l) == 2
    }
    port_map |= {
        l["inner"][0]: (l["outer"][1], 1) for l in ports.values() if len(l) == 2
    }
    return ports["AA"]["outer"][1], ports["ZZ"]["outer"][1], port_map


class DonutAStar(AStar):
    def __init__(self, maze):
        super().__init__(visit_closed=False)
        self.maze = maze
        self.start, self.goal, self.ports = portals(maze)

    def neighbors(self, node):
        for d in Point.UDLR.values():
            if self.maze.get(node + d, " ") == ".":
                yield node + d
            if node + d in self.ports:
                yield self.ports[node + d][0]

    def solve(self):
        return super().solve(self.start, self.goal)


part_one(DonutAStar(donut_maze_p0).solve().cost())

# Part 2


class DonutP2AStar(AStar):
    def __init__(self, maze):
        super().__init__(visit_closed=False)
        self.maze = maze
        self.start, self.goal, self.ports = portals(maze)

    def neighbors(self, node):
        pos, lvl = node
        for d in Point.UDLR.values():
            if self.maze.get(pos + d, " ") == ".":
                yield (pos + d, lvl)
            if pos + d in self.ports:
                p, l = self.ports[pos + d]
                if lvl + l >= 0:
                    yield (p, lvl + l)

    def solve(self):
        return super().solve((self.start, 0), (self.goal, 0))


part_two(DonutP2AStar(donut_maze_p1).solve().cost())
