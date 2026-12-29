from libs import *
from intcode import IntCode
import sys

# Parse input

program = [int(n) for n in read("input").split(",")]

if read.from_example:
    print_error("No example for this day.")
    sys.exit(0)

# Part 1

springscript_p1 = """
NOT A J
NOT B T
OR T J
NOT C T
OR T J
AND D J
"""


class SpringDroid:
    def __init__(self, springscript: str):
        self.springscript = springscript.strip()
        self.damage = None
        self.runner = IntCode(program, iter(self)).runner()

    def start(self, command):
        self.springscript += f"\n{command}\n"
        instructions = ""
        for c in self.runner:
            if c > 255:
                self.damage = c
                continue
            instructions += chr(c)
            if chr(c) == "\n":
                # print(instructions)
                instructions = ""
        return self

    def __iter__(self):
        for c in self.springscript:
            yield ord(c)


part_one(SpringDroid(springscript_p1).start("WALK").damage)

# Part 2

springscript_p2 = """
NOT A J
NOT B T
OR T J
NOT C T
OR T J
AND D J
NOT E T
NOT T T
OR H T
AND T J
"""

part_two(SpringDroid(springscript_p2).start("RUN").damage)
