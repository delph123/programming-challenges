from libs import *
from intcode import IntCode

# Parse input

program_p1, program_p2 = split_or_duplicate(read("example"), sep="\n\n")

program_p1 = [int(n) for n in program_p1.split(",")]
program_p2 = [int(n) for n in program_p2.split(",")]

# Part 1

part_one(list(IntCode(program_p1, iter([1])).runner()), sep=",")

# Part 2

part_two(list(IntCode(program_p2, iter([2])).runner()), sep=",")
