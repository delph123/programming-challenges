from libs import *

# Parse input

program_p1, program_p2 = split_or_duplicate(read("example"), sep="\n\n")

program_p1 = [int(n) for n in program_p1.split(",")]
program_p2 = [int(n) for n in program_p2.split(",")]

# Part 1


class IntCode:
    def __init__(self, program, input_channel=None):
        self.program = deepcopy(program)
        self.input_channel = input_channel
        self.ip = 0

    def get(self, pmode, pnum=1):
        r = []
        for offset in range(pnum):
            v = self.program[self.ip + offset + 1]
            if (pmode // (10**offset)) % 10 == 1:
                r.append(v)
            else:
                r.append(self.program[v])
        if pnum == 1:
            return r[0]
        else:
            return r

    def set(self, ptr, val):
        self.program[self.program[ptr]] = val

    def runner(self):
        while self.program[self.ip] != 99:
            opcode = self.program[self.ip] % 100
            pmode = self.program[self.ip] // 100
            match opcode:
                case 1:
                    a, b = self.get(pmode, 2)
                    self.set(self.ip + 3, a + b)
                    self.ip += 4
                case 2:
                    a, b = self.get(pmode, 2)
                    self.set(self.ip + 3, a * b)
                    self.ip += 4
                case 3:
                    self.set(self.ip + 1, next(self.input_channel))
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
                    self.set(self.ip + 3, 1 if a < b else 0)
                    self.ip += 4
                case 8:
                    a, b = self.get(pmode, 2)
                    self.set(self.ip + 3, 1 if a == b else 0)
                    self.ip += 4


def amplifier(program, phase_settings):
    runner = None
    for i, setting in enumerate(phase_settings):
        if i == 0:
            input_channel = iter([setting, 0])
        else:
            input_channel = chain(iter([setting]), runner)
        runner = IntCode(program, input_channel).runner()
    return next(runner)


def best_amplifier(program):
    return max(amplifier(program, settings) for settings in permutations(range(5), 5))


part_one(best_amplifier(program_p1))

# Part 2


class Looper:
    def drain(self, it):
        self.cache = []
        while True:
            try:
                self.cache.append(next(it))
            except StopIteration:
                break

    def echo(self):
        i = 0
        while i < len(self.cache):
            yield self.cache[i]
            i += 1


def amplifier_p2(program, phase_settings):
    runner = None
    looper = Looper()
    for i, setting in enumerate(phase_settings):
        if i == 0:
            input_channel = chain(iter([setting, 0]), looper.echo())
        else:
            input_channel = chain(iter([setting]), runner)
        runner = IntCode(program, input_channel).runner()
    looper.drain(runner)
    return looper.cache[-1]


def best_amplifier_p2(program):
    return max(
        amplifier_p2(program, settings) for settings in permutations(range(5, 10), 5)
    )


part_two(best_amplifier_p2(program_p2))
