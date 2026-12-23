from libs import *
import matplotlib.pyplot as plt

# Parse input

matcher = create_matcher([("<x={int}, y={int}, z={int}>", (0, 1, 2))])

moon_system = [(matcher(l), (0, 0, 0)) for l in read_lines("example")]

STEPS = 100 if read.from_example else 1000

# Part 1


def move(moon_system):
    next_ms = []
    for m, (p0, v0) in enumerate(moon_system):
        delta_v = tuple(
            sum(sign(p[i] - p0[i]) for j, (p, _) in enumerate(moon_system) if j != m)
            for i in range(3)
        )
        vel = tuple(v0[i] + delta_v[i] for i in range(3))
        pos = tuple(p0[i] + vel[i] for i in range(3))
        next_ms.append((pos, vel))
    return next_ms


def energy(moon_system):
    return sum(
        sum(abs(p[i]) for i in range(3)) * sum(abs(v[i]) for i in range(3))
        for p, v in moon_system
    )


part_one(energy(compose(STEPS * [move], moon_system)))

# Part 2


def smallest_cycle_xyz(moon_system):
    # The moon system is moving independently in each axis (there is no influences between
    # X, Y and Z positions and velocities). We can compute the cycles for each coordinates
    # independently.
    visited = [set() for _ in range(3)]
    s0 = -1
    while (s := sum(len(vset) for vset in visited)) != s0:
        s0 = s
        for i, vset in enumerate(visited):
            # the moon system projected on axis "i"
            vset.add(tuple((p[i], v[i]) for p, v in moon_system))
        moon_system = move(moon_system)

    # We've got the cycle length for each axis, we can compute the cycle length for all
    # axis at the same time with Least Common Multiple.
    return lcm(*(len(vset) for vset in visited))


part_two(smallest_cycle_xyz(moon_system))
