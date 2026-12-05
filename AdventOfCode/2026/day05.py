from libs import *

# Parse input


def compile(button: str):
    if button == "bksp":
        return lambda n: n // 10
    if button == "oct":
        return lambda n: int(oct(n)[2:])
    if button[0] == "*":
        a = int(button[1:])
        return lambda n: n * a
    if button[0] == "/":
        a = int(button[1:])
        return lambda n: n // a
    if button.find("->") > 0:
        a, b = button.split("->")
        return lambda n: int(str(n).replace(a, b))
    a = int(button)
    return lambda n: 10 * n + a


compiled_buttons = [compile(b[1:-1]) for b in read("example").split()]

# Part 1


def reachable(num_presses):
    if num_presses == 0:
        return {0}
    last_rset = reachable(num_presses - 1)
    reachable_numbers = set()
    for button in compiled_buttons:
        for r in last_rset:
            reachable_numbers.add(button(r))
    reachable_numbers |= last_rset
    return reachable_numbers


part_one(sum(reachable(3)))

# Part 2


def reachable_numbers_below(max):
    reachable_numbers = {0}
    last_rset = {0}
    while len(last_rset) > 0:
        current_rset = set()
        for button in compiled_buttons:
            for r in last_rset:
                candidate = button(r)
                if candidate < max and candidate not in reachable_numbers:
                    current_rset.add(button(r))
        reachable_numbers |= current_rset
        last_rset = current_rset

    return reachable_numbers


part_two(sum(reachable_numbers_below(10000)))
