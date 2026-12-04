from libs import *

# Parse input

instructions = [part.splitlines() for part in read("example").split("\n\n")]

if read.from_example:
    instructions, instructions_p2 = instructions
else:
    instructions = instructions[0]
    instructions_p2 = instructions

# Part 1


def find_root_seq(seq, length):
    s0 = ["?"] * length
    for s in batched(seq, length):
        for j in range(len(s)):
            if s[j] == "?" or s0[j] == s[j]:
                continue
            if s0[j] == "?":
                s0[j] = s[j]
            else:
                s0 = None
                break
        if s0 is None:
            break
    return s0


def smallest_root_seq(seq):
    return next(filter(None, (find_root_seq(seq, i) for i in range(1, len(seq) + 1))))


part_one(sum(len(smallest_root_seq(instr)) for instr in instructions))

# Part 2

part_two(len(smallest_root_seq("".join(instructions_p2))))
