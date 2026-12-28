from libs import *

# Parse input

grids = split_or_duplicate(read("example"), sep="\n\n\n")
grid_p0, grid_p1 = [Grid([list(row) for row in g.splitlines()]) for g in grids]

# Part 1


def poi(g):
    start = {}
    keys = {}
    doors = {}
    for p in g:
        if g[p] in "#.":
            continue
        if g[p] in "@0123":
            start[g[p]] = p
        elif g[p] == g[p].lower():
            keys[g[p]] = p
        else:
            doors[g[p]] = p
    return start, keys, doors


def reachable_from(g, start):
    nodes = {}
    visited = set()
    frontier = {start}
    passage = "." + g[start]
    dist = 0
    while frontier:
        visited |= frontier
        frontier = {
            f + d
            for f in frontier
            for d in Point.UDLR.values()
            if g[f] in passage and g[f + d] != "#" and f + d not in visited
        }
        dist += 1
        nodes |= {g[f]: dist for f in frontier if g[f] != "."}
    return nodes


def distance_graph(g, objects):
    return {o: reachable_from(g, p) for o, p in objects.items()}


def all_shortest_paths(graph, start, goal, opened, excluded, dist):
    if goal in graph[start]:
        return [(opened, dist + graph[start][goal])]
    found = []
    excl = excluded.copy()
    for door, d in graph[start].items():
        if door == "@" or door.upper() != door or door in excluded or door in opened:
            continue
        found.extend(
            all_shortest_paths(graph, door, goal, opened | {door}, excl, dist + d)
        )
        excl.add(door)
    return found


def map_grid(graph, keys):
    neighbours = {}
    for a, b in combinations(sorted(keys.keys()), 2):
        neighbours[(a, b)] = all_shortest_paths(graph, a, b, set(), set(), 0)
    return {n: l for n, l in neighbours.items() if len(l) > 0}


class KeyCollectorAStar(AStar):
    def __init__(self, g):
        super().__init__(visit_closed=False, debug=False)
        self.start, self.keys, self.doors = poi(g)
        self.graph = distance_graph(g, self.start | self.keys | self.doors)
        self.neighbor_graph = map_grid(self.graph, self.start | self.keys)

    def heuristic_cost_estimate(self, current, cost, goal=None):
        current_obj, collected_keys = current
        excluded_keys = collected_keys - {current_obj}
        h = cost
        for k in self.keys.keys() - collected_keys:
            h += min(
                (
                    min(d for _, d in l)
                    for (a, b), l in self.neighbor_graph.items()
                    if (a == k and b not in excluded_keys)
                    or (b == k and a not in excluded_keys)
                ),
                default=0,
            )
        return h

    def cost_between(self, n1, n2):
        (c1, _), (c2, k2) = n1, n2
        l = self.neighbor_graph[tuple(sorted([c1, c2]))]
        opened_doors = {k.upper() for k in k2}
        return min(dist for doors, dist in l if doors & opened_doors == doors)

    def neighbors(self, node):
        current_obj, collected_keys = node
        opened_doors = {k.upper() for k in collected_keys}
        for (a, b), l in self.neighbor_graph.items():
            if not ((a == current_obj) or (b == current_obj)):
                continue
            if any(doors & opened_doors == doors for doors, _ in l):
                t = a if b == current_obj else b
                yield (t, collected_keys | {t})

    def is_goal_reached(self, current, goal=None):
        _, collected_keys = current
        return len(collected_keys) == len(self.keys) + 1

    def solve(self):
        return super().solve(("@", frozenset("@")), None)


part_one(KeyCollectorAStar(grid_p0).solve().cost())

# Part 2


class KeyCollectorP2AStar(AStar):
    def __init__(self, g: Grid):
        super().__init__(visit_closed=False, debug=False)
        center = g.index("@")
        g[center] = "#"
        for d in Point.UDLR.values():
            g[center + d] = "#"
        for i, d in enumerate(Point.DIAGONALS.values()):
            g[center + d] = str(i)
        self.start, self.keys, self.doors = poi(g)
        self.graph = distance_graph(g, self.start | self.keys | self.doors)
        self.neighbor_graph = map_grid(self.graph, self.start | self.keys)

    def heuristic_cost_estimate(self, current, cost, goal=None):
        current_obj, collected_keys = current
        excluded_keys = collected_keys - set(current_obj)
        h = cost
        for k in self.keys.keys() - collected_keys:
            h += min(
                (
                    min(d for _, d in l)
                    for (a, b), l in self.neighbor_graph.items()
                    if (a == k and b not in excluded_keys)
                    or (b == k and a not in excluded_keys)
                ),
                default=0,
            )
        return h

    def cost_between(self, n1, n2):
        (c1, _), (c2, k2) = n1, n2
        i = next(i for i in range(4) if c1[i] != c2[i])
        l = self.neighbor_graph[tuple(sorted([c1[i], c2[i]]))]
        opened_doors = {k.upper() for k in k2}
        return min(dist for doors, dist in l if doors & opened_doors == doors)

    def neighbors(self, node):
        current_obj, collected_keys = node
        opened_doors = {k.upper() for k in collected_keys}
        for i in range(4):
            for (a, b), l in self.neighbor_graph.items():
                if not ((a == current_obj[i]) or (b == current_obj[i])):
                    continue
                if any(doors & opened_doors == doors for doors, _ in l):
                    t = a if b == current_obj[i] else b
                    end = tuple(t if j == i else c for j, c in enumerate(current_obj))
                    yield (end, collected_keys | {t})

    def is_goal_reached(self, current, goal=None):
        _, collected_keys = current
        return len(collected_keys) == len(self.keys) + len(self.start)

    def solve(self):
        starting_point = (tuple(self.start.keys()), frozenset(self.start.keys()))
        return super().solve(starting_point, None)


part_two(KeyCollectorP2AStar(grid_p1).solve().cost())
