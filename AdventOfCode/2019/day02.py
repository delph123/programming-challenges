from libs import *

# Parse input

program = [int(n) for n in read("example").split(",")]

# Part 1


def restore(p, noun, verb):
    p = deepcopy(p)
    p[1] = noun
    p[2] = verb
    return p


def run(p):
    ip = 0
    while p[ip] != 99:
        opcode, a, b, c = p[ip : ip + 4]
        match opcode:
            case 1:
                p[c] = p[a] + p[b]
            case 2:
                p[c] = p[a] * p[b]
        ip += 4
    return p


if read.from_example:
    part_one(run(deepcopy(program))[0])
else:
    part_one(run(restore(program, 12, 2))[0])

# Part 2


def determine(n, max_bound):
    for noun in range(max_bound):
        for verb in range(max_bound):
            if run(restore(program, noun, verb))[0] == n:
                return 100 * noun + verb


if read.from_example:
    part_two(determine(3500, 12))
else:
    part_two(determine(19690720, 100))
