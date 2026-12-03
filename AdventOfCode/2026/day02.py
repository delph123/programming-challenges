from libs import *

# Parse input

waypoints = "roygbv"
program = read("example")

# Part 1


def dist(s, t):
    d = waypoints.index(t) - waypoints.index(s)
    return len(waypoints) + d if d <= 0 else d


def robot_distance(prog):
    return sum(dist(s, t) for (s, t) in pairwise(prog))


part_one(robot_distance("r" + program))

# Part 2


def optimized_robot_distance(prog):
    # unoptimized path (non-maximal jumps)
    p = sorted(Counter(prog), key=lambda x: "rvbgyo".index(x))
    return robot_distance(p) + len(waypoints) * (len(prog) - len(p))


part_two(optimized_robot_distance("r" + program))
