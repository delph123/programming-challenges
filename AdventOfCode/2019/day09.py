from libs import *

# Parse input

program_p1, program_p2 = split_or_duplicate(read("example"), sep="\n\n")

program_p1 = [int(n) for n in program_p1.split(",")]
program_p2 = [int(n) for n in program_p2.split(",")]

# Part 1


class IntCode:
    def __init__(self, program, input_channel=None):
        self.program = defaultdict(int)
        self.program |= {i: n for i, n in enumerate(program)}
        self.input_channel = input_channel
        self.ip = 0
        self.relative_base = 0

    def get(self, pmode, pnum=1):
        r = []
        for offset in range(pnum):
            v = self.program[self.ip + offset + 1]
            mode = (pmode // (10**offset)) % 10
            if mode == 0:
                r.append(self.program[v])
            elif mode == 1:
                r.append(v)
            elif mode == 2:
                r.append(self.program[self.relative_base + v])
            else:
                raise ValueError(f"Unkown parameter more {mode}")
        if pnum == 1:
            return r[0]
        else:
            return r

    def set(self, ptr, pmode, val):
        if pmode % 10 == 0:
            self.program[self.program[ptr]] = val
        elif pmode % 10 == 1:
            raise ValueError("Setting in direct mode is impossible")
        elif pmode % 10 == 2:
            self.program[self.relative_base + self.program[ptr]] = val
        else:
            raise ValueError(f"Unkown parameter more {pmode}")

    def runner(self):
        while self.program[self.ip] != 99:
            opcode = self.program[self.ip] % 100
            pmode = self.program[self.ip] // 100
            match opcode:
                case 1:
                    a, b = self.get(pmode, 2)
                    self.set(self.ip + 3, pmode // 100, a + b)
                    self.ip += 4
                case 2:
                    a, b = self.get(pmode, 2)
                    self.set(self.ip + 3, pmode // 100, a * b)
                    self.ip += 4
                case 3:
                    self.set(self.ip + 1, pmode, next(self.input_channel))
                    self.ip += 2
                case 4:
                    yield self.get(pmode)
                    self.ip += 2
                case 5:
                    a, b = self.get(pmode, 2)
                    if a != 0:
                        self.ip = b
                    else:
                        self.ip += 3
                case 6:
                    a, b = self.get(pmode, 2)
                    if a == 0:
                        self.ip = b
                    else:
                        self.ip += 3
                case 7:
                    a, b = self.get(pmode, 2)
                    self.set(self.ip + 3, pmode // 100, 1 if a < b else 0)
                    self.ip += 4
                case 8:
                    a, b = self.get(pmode, 2)
                    self.set(self.ip + 3, pmode // 100, 1 if a == b else 0)
                    self.ip += 4
                case 9:
                    self.relative_base += self.get(pmode)
                    self.ip += 2
                case _:
                    raise ValueError(f"Unkown opcode {self.program[self.ip]}")


part_one(list(IntCode(program_p1, iter([1])).runner()), sep=",")

# Part 2

part_two(list(IntCode(program_p2, iter([2])).runner()), sep=",")
