from libs import *
from intcode import IntCode

# Parse input

program = [int(n) for n in read("example").split(",")]

if read.from_example:
    print_error("No example for this day.")

# Part 1


class Robot:
    def __init__(self):
        self.pos = Point.ZERO
        self.dir = Point.UDLR["^"]
        self.pannel = defaultdict(int)
        self.runner = IntCode(program, self).runner()

    def __iter__(self):
        return self

    def __next__(self):
        return self.pannel[self.pos]

    def start(self, starting_color):
        self.pannel[self.pos] = starting_color
        while True:
            try:
                self.pannel[self.pos] = next(self.runner)
                self.dir = self.dir.rotate(-90 + 180 * next(self.runner))
                self.pos += self.dir
            except StopIteration:
                break
        return self

    def print_pannel(self):
        p_min, p_size = Point.clipping_box(self.pannel)
        g = Grid.of_size(p_size.x, p_size.y).fill(" ")
        for p, c in self.pannel.items():
            if c == 1:
                g[p - p_min] = "#"
        return g


part_one(len(Robot().start(0).pannel))

# Part 2

part_two(Robot().start(1).print_pannel())
