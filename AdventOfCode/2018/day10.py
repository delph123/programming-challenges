from libs import *

# Parse input

points_of_light = read_lines("example", ignore=["position=<", "velocity=<", ">", ","])
points_of_light = [[int(n) for n in l.split()] for l in points_of_light]
points_of_light = [(Point(a, b), Point(c, d)) for a, b, c, d in points_of_light]

# Part 1


def move(points, times):
    return [p + times * v for p, v in points]


def smallest_clip(points):
    _, current_size = Point.clipping_box(move(points, 0))
    for t in range(100000):
        _, size = Point.clipping_box(move(points, t))
        if size.area() > current_size.area():
            return t - 1
        current_size = size


def draw(points):
    p_min, p_size = Point.clipping_box(points)
    g = Grid.of_size(p_size.x, p_size.y).fill(" ")
    for c in points:
        g[c - p_min] = "#"
    return g


part_one(draw(move(points_of_light, smallest_clip(points_of_light))))

# Part 2

part_two(smallest_clip(points_of_light))
