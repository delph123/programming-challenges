from libs import *

# Parse input

matcher = create_matcher(
    [
        ("deal into new stack", ("reverse", "")),
        ("deal with increment {int}", ("rotate", 0)),
        ("cut {int}", ("cut", 0)),
    ]
)

shuffling_process = [matcher(r) for r in read_lines("example")]

# Part 1


def reverse(deck, _):
    return list(reversed(deck))


def cut(deck, n):
    return deck[n:] + deck[:n]


def rotate(deck, n):
    d = [0] * len(deck)
    j = 0
    for i in range(len(deck)):
        d[j] = deck[i]
        j = (j + n) % len(deck)
    return d


def apply_shuffling_process(recipe, deck):
    techniques = {"reverse": reverse, "cut": cut, "rotate": rotate}
    d = deck
    for t, n in recipe:
        d = techniques[t](d, n)
    return d


if read.from_example:
    part_one(apply_shuffling_process(shuffling_process, list(range(10))), sep=" ")
else:
    part_one(apply_shuffling_process(shuffling_process, list(range(10007))).index(2019))

# Part 2


def reverse_p2(size, pos, _):
    return size - pos - 1


def cut_p2(size, pos, n):
    n = n % size
    if pos < size - n:
        return pos + n
    else:
        return pos + n - size


def rotate_p2(size, pos, n):
    # Find x where (x * n) % size == pos
    # Using python's pow builtin, since pow(base, -1, mod)
    # computes the inverse to base modulo mod:
    #   inv_base * base % mod == 1
    # Using n as base and size as mod, we can multiply by pos
    # to get the value of x by applying mod size again.
    return (pos * pow(n, -1, size)) % size


def apply_shuffling_process_p2(recipe, deck_size, position):
    techniques = {"reverse": reverse_p2, "cut": cut_p2, "rotate": rotate_p2}
    pos = position
    for t, n in reversed(recipe):
        pos = techniques[t](deck_size, pos, n)
    return pos


def apply_shuffling_process_multi(recipe, deck_size, position, times):
    pos = [position]
    for _ in range(2):
        pos.append(apply_shuffling_process_p2(recipe, deck_size, pos[-1]))

    # Assuming pos(n) = (a * pos(n-1) + b) % size, we can compute a & b:
    #   pos(n) - pos(n-1) = a * (pos(n-1) - pos(n-2)) % size
    # so we can use rotate_p2 to compute a
    a = rotate_p2(deck_size, pos[-1] - pos[-2], pos[-2] - pos[-3])
    # and b
    #   pos(n) - a * pos(n-1) = b % size
    b = (pos[-1] - pos[-2] * a) % deck_size

    # so pos(n) can be expanded:
    #   pos(n) = a^n * pos(0) + a^(n-1) * b + a^(n-2) * b + .. + b % size
    # factoring out b and using the sum of a geometric series formula
    #   pos(n) = a^n * pos(0) + b * (a^n - 1) / (a - 1) % size
    # Let's compute b / (a - 1) % size by using the inverse to (a - 1) mod size
    k = b * pow(a - 1, -1, deck_size) % deck_size

    # Finally we can compute the final pos(n) with the closed-form formula
    #   pos(n) = a^n * (pos(0) + k) - k % size
    return (pow(a, times, deck_size) * (position + k) - k) % deck_size


if read.from_example:
    part_two(
        [apply_shuffling_process_p2(shuffling_process, 10, i) for i in range(10)],
        sep=" ",
    )
else:
    DECK_SIZE = 119315717514047
    NUMBER_OF_APPLICATIONS = 101741582076661
    POSITION = 2020

    part_two(
        apply_shuffling_process_multi(
            shuffling_process, DECK_SIZE, POSITION, NUMBER_OF_APPLICATIONS
        )
    )
