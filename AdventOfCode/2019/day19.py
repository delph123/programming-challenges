from libs import *
from intcode import IntCode
import sys

# Parse input

program = [int(n) for n in read("input").split(",")]

if read.from_example:
    print_error("No example for this day.")
    sys.exit(0)

# Part 1


class Drone:
    def __init__(self):
        self.beam_offset = {}

    def beam_status(self, p: Point):
        return next(IntCode(program, iter(p.coordinates())).runner())

    def picture_beam_shape(self, size):
        g = Grid.of_size(size, size)
        for p in g:
            g[p] = self.beam_status(p)
        return g

    def beam_at(self, x):
        if not x in self.beam_offset:
            y_min = max(
                (by for bx, (by, _) in self.beam_offset.items() if bx < x), default=0
            )

            y = y_min
            while self.beam_status(Point(x, y)) == 0:
                y += 1
            y_min = y
            while self.beam_status(Point(x, y)) == 1:
                y += 1
            self.beam_offset[x] = (y_min, (y - y_min))

        return self.beam_offset[x]

    def fit_inside_beam_at(self, x, size):
        (y_min, y_size) = self.beam_at(x)
        if y_size < size:
            return False
        (y_min_100, _) = self.beam_at(x + size - 1)
        return y_min_100 <= y_min + y_size - size

    def find_space(self, size):
        n = size - 1
        while not self.fit_inside_beam_at(n, size):
            n *= 2
        r = range(n // 2, n + 1)
        x_min_idx = bisect(
            r, True, key=lambda x: self.fit_inside_beam_at(x, size), smallest=True
        )
        x_min = r[x_min_idx]
        y_min, _ = self.beam_at(x_min + size - 1)
        return Point(x_min, y_min)


part_one(Drone().picture_beam_shape(50).count(1))

# Part 2

part_two(Drone().find_space(100).dot(Point(10000, 1)))
