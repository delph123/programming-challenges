from libs import *

# Parse input

signal = [[int(n) for n in m] for m in split_or_duplicate(read("example"), sep="\n\n")]

BASE_PATTERN = [0, 1, 0, -1]

# Part 1


def pattern(rep, length):
    c = cycle(chain.from_iterable(zip(*[BASE_PATTERN for _ in range(rep)])))
    return islice(c, 1, length + 1)


def fft(sig):
    out = []
    for rep in range(1, len(sig) + 1):
        s = sum(a * b for a, b in zip(sig, pattern(rep, len(sig))))
        out.append(abs(s) % 10)
    return out


part_one(compose(100 * [fft], signal[0])[:8], sep="")

# Part 2


def num(digits):
    return sum(d * 10**i for i, d in enumerate(reversed(digits)))


def fast_fft(sig):
    # Output signal (computed from in reverse from the end)
    out = []
    # Partial sum (starts by last digit)
    s = 0
    # The output should eventually cycle since input signal is repeated. The cycle length
    # depends on the last digit of sum of signal. If sum(signal) % 10 = 0, the cycle length
    # is exactly len(signal), if it's divisible by 5, the cycle start after two repetitions
    # of signal (5 + 5 = 10). Hence, if len(signal) is divisible by 2, cycle requires 5
    # repetitions and 10 for 1, 3, 7 and 9.
    rep = 10 // gcd(10, sum(sig) % 10)
    # Compute output signal before it repeats, that should be enough for next loop of fft.
    for i in range(rep * len(sig)):
        s = (s + sig[(-i - 1) % len(sig)]) % 10
        out.append(s)
    return list(reversed(out))


def decode(sig):
    out = compose(100 * [fast_fft], sig)
    offset = (num(sig[:7]) - len(sig) * 10000) % len(out)
    return out[offset : offset + 8]


part_two(decode(signal[1]), sep="")
