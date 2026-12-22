from libs import *
from math import pi

# Parse input

asteroids = read_grid("example").find_all("#")

# Part 1


def visible(asteroids, p1, p2):
    v = p2 - p1
    t = gcd(v.x, v.y)
    v //= t
    for i in range(1, t):
        if p1 + i * v in asteroids:
            return False
    return True


def visible_from(asteroids, p):
    return {a for a in asteroids if a != p and visible(asteroids, p, a)}


def best_location(asteroids):
    return max(asteroids, key=lambda a: len(visible_from(asteroids, a)))


part_one(len(visible_from(asteroids, best_location(asteroids))))

# Part 2


def vaporize(asteroids):
    a = best_location(asteroids)
    remaining = asteroids - {a}
    v = []
    while neighboors := visible_from(remaining, a):
        v += sorted(neighboors, key=lambda p: ((p - a).phase(Point(0, -1))) % (2 * pi))
        remaining -= neighboors
    return v


part_two(vaporize(asteroids)[199].dot(Point(100, 1)))
