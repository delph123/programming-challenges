from libs import *

# Parse input

pw_ranges = read_lines("example")

if read.from_example:
    pw_range_p0 = [int(n) for n in pw_ranges[0].split(",")]
    pw_range_p1 = [int(n) for n in pw_ranges[1].split(",")]
else:
    pw_ranges = [int(n) for n in pw_ranges[0].split("-")]
    pw_range_p0 = range(pw_ranges[0], pw_ranges[1] + 1)
    pw_range_p1 = range(pw_ranges[0], pw_ranges[1] + 1)


# Part 1


def meets_criteria(n):
    if n < 100000 or n > 999999:
        return False
    n = str(n)
    return any(a == b for a, b in pairwise(n)) and all(a <= b for a, b in pairwise(n))


if read.from_example:
    part_one({v: meets_criteria(v) for v in pw_range_p0})
else:
    part_one(sum(meets_criteria(n) for n in pw_range_p0))

# Part 2


def meets_criteria_p2(n):
    if not meets_criteria(n):
        return False
    n = str(n)
    g = n[0]
    s = 1
    for c in n[1:]:
        if c == g:
            s += 1
        else:
            if s == 2:
                return True
            g = c
            s = 1
    return s == 2


if read.from_example:
    part_two({v: meets_criteria_p2(v) for v in pw_range_p1})
else:
    part_two(sum(meets_criteria_p2(n) for n in pw_range_p1))
