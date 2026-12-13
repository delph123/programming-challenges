from libs import *

# Parse input

seed, pw_start, pw_len = read_lines("example")
seed = seed.split(": ")[1]
pw_start = int(pw_start.split(": ")[1])
pw_len = int(pw_len.split(": ")[1])


# Part 1


def password_p1(seed, pw_start, pw_len):
    password = seed[:]
    step = 0
    while len(password) < pw_start + pw_len:
        password += "".join(reversed(password[step : 2 * step + 1]))
        step += 1
    return password[pw_start - 1 : pw_start - 1 + pw_len]


part_one(password_p1(seed, pw_start, pw_len))


# Part 2


def size_at_step(n):
    return len(seed) + n * (n + 1) // 2


def step_for_size(n):
    start = int(sqrt(1 + 8 * (n - len(seed))) / 2 - 0.5)
    if size_at_step(start) >= n:
        while size_at_step(start) >= n:
            start -= 1
        return start + 1
    else:
        while size_at_step(start) < n:
            start += 1
        return start


def password_p2(seed, pw_start, pw_len):
    if pw_start < 100:
        return password_p1(seed, pw_start, pw_len)
    needed_size = pw_start + pw_len - 1
    needed_step = step_for_size(needed_size)
    size_s_1 = size_at_step(needed_step - 1)
    if pw_start > size_s_1:
        req_start = 2 * needed_step - (pw_start - size_s_1) - pw_len + 1
        seg = password_p2(seed, req_start, pw_len)
        return "".join(reversed(seg))
    else:
        seg_1_len = needed_size - size_s_1
        seg_1_start = 2 * needed_step - seg_1_len
        seg_1 = password_p2(seed, seg_1_start, seg_1_len)
        seg_2_len = pw_len - seg_1_len
        seg_2_start = needed_step - 1
        seg_2 = password_p2(seed, seg_2_start, seg_2_len)
        return "".join(reversed(seg_2)) + "".join(reversed(seg_1))


part_two(password_p2(seed, 100000000000000 + pw_start, pw_len))
