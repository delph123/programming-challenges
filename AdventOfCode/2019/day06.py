from libs import *

# Parse input

orbits_raw = read("example").split("\n\n")

orbits_p1 = {l.split(")")[1]: l.split(")")[0] for l in orbits_raw[0].splitlines()}

if read.from_example:
    orbits_p2 = {l.split(")")[1]: l.split(")")[0] for l in orbits_raw[1].splitlines()}
else:
    orbits_p2 = {}

# Part 1


def total_num_orbits(orbits):
    d = 0
    t = 0
    current = {"COM"}
    while current:
        n = set()
        for c in current:
            n |= {a for a, b in orbits.items() if b == c}
        d += 1
        t += d * len(n)
        current = n
    return t


part_one(total_num_orbits(orbits_p1))

# Part 2


def parental_orbits(orbits, obj):
    p = []
    current = obj
    while current in orbits:
        p.append(orbits[current])
        current = orbits[current]
    return p


def orbital_transfers(orbits, src, tgt):
    a = parental_orbits(orbits, src)
    b = parental_orbits(orbits, tgt)
    m = min(len(a), len(b))
    common = next((i for i in range(m) if a[-i - 1] != b[-i - 1]), m)
    return a[1 : -common + 1] + list(reversed(b[:-common]))


part_two(len(orbital_transfers(orbits_p1 | orbits_p2, "YOU", "SAN")))
