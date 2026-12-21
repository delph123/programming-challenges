from libs import *

# Parse input

program = [int(n) for n in read("example").split(",")]

# Part 1


def intcode_get(p, ip, pmode, pnum):
    r = []
    for offset in range(pnum):
        v = p[ip + offset + 1]
        if (pmode // (10**offset)) % 10 == 1:
            r.append(v)
        else:
            r.append(p[v])
    if pnum == 1:
        return r[0]
    else:
        return r


def run(p, inputs):
    p = deepcopy(p)
    outputs = []
    i = 0
    ip = 0
    while p[ip] != 99:
        opcode = p[ip] % 100
        pmode = p[ip] // 100
        match opcode:
            case 1:
                a, b = intcode_get(p, ip, pmode, 2)
                p[p[ip + 3]] = a + b
                ip += 4
            case 2:
                a, b = intcode_get(p, ip, pmode, 2)
                p[p[ip + 3]] = a * b
                ip += 4
            case 3:
                p[p[ip + 1]] = inputs[i]
                i += 1
                ip += 2
            case 4:
                outputs.append(intcode_get(p, ip, pmode, 1))
                ip += 2
            case 5:
                a, b = intcode_get(p, ip, pmode, 2)
                if a != 0:
                    ip = b
                else:
                    ip += 3
            case 6:
                a, b = intcode_get(p, ip, pmode, 2)
                if a == 0:
                    ip = b
                else:
                    ip += 3
            case 7:
                a, b = intcode_get(p, ip, pmode, 2)
                p[p[ip + 3]] = 1 if a < b else 0
                ip += 4
            case 8:
                a, b = intcode_get(p, ip, pmode, 2)
                p[p[ip + 3]] = 1 if a == b else 0
                ip += 4
    return outputs


part_one(run(program, [1])[-1])

# Part 2

part_two(run(program, [5 if not read.from_example else 11])[-1])
