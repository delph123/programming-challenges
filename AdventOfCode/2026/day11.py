from libs import *

# Parse input

software = [l[6:].split(" if ") for l in read_lines("example")]
software = [
    (l[0].split(), l[1][4:].split() if len(l) == 2 else ("#", "0")) for l in software
]
software = [
    (a[1], int(a[0 if a[1] == "-" else 2]), b[0], int(b[1])) for a, b in software
]

# Part 1


def run(start):
    acc = start
    for op_sign, val, if_sign, if_val in software:
        if (
            if_sign == "#"
            or (if_sign == "<" and acc < if_val)
            or (if_sign == ">" and acc > if_val)
        ):
            acc = val + (acc if op_sign == "+" else -acc)
    return acc


part_one(run(2026))


# Part 2


def merge(intervals):
    iv = sorted(intervals, key=itemgetter(0))
    acc = set()
    a0, b0 = iv[0]
    for a, b in iv[1:]:
        if b0 + 1 < a:
            acc.add((a0, b0))
            a0, b0 = a, b
        elif b > b0:
            b0 = b
    acc.add((a0, b0))
    return acc


def reversed_run(start):
    acc = {(start, start)}
    for i, (s, val, if_sign, if_val) in enumerate(reversed(software)):
        acc0 = set()
        if if_sign == "#" and s == "+":
            acc0 = {(a - val, b - val) for a, b in acc}
        if if_sign == "#" and s == "-":
            acc0 = {(val - b, val - a) for a, b in acc}
        if if_sign == "<" and s == "+":
            for a, b in acc:
                if a >= if_val:
                    acc0.add((a, b))
                elif b >= if_val:
                    acc0.add((if_val, b))
                if b < val + if_val:
                    acc0.add((a - val, b - val))
                elif a < val + if_val:
                    acc0.add((a - val, if_val - 1))
        if if_sign == "<" and s == "-":
            for a, b in acc:
                if a >= if_val:
                    acc0.add((a, b))
                elif b >= if_val:
                    acc0.add((if_val, b))
                if a > val - if_val:
                    acc0.add((val - b, val - a))
                elif b > val - if_val:
                    acc0.add((-if_val - 1, val - a))
        if if_sign == ">" and s == "+":
            for a, b in acc:
                if b <= if_val:
                    acc0.add((a, b))
                elif a <= if_val:
                    acc0.add((a, if_val))
                if a > val + if_val:
                    acc0.add((a - val, b - val))
                elif b > val + if_val:
                    acc0.add((if_val + 1, b - val))
        if if_sign == ">" and s == "-":
            for a, b in acc:
                if b <= if_val:
                    acc0.add((a, b))
                elif a <= if_val:
                    acc0.add((a, if_val))
                if b < val - if_val:
                    acc0.add((val - b, val - a))
                elif a < val - if_val:
                    acc0.add((val - b, -if_val - 1))
        acc = merge(acc0)
    return acc


part_two(sum(b - a + 1 for (a, b) in reversed_run(2026)))
