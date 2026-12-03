from libs import *

# Parse input

crates_id = [int(n) for n in read_lines("example")]

# Part 1

part_one(prod(n for (n, _) in Counter(crates_id).most_common(3)))

# Part 2

part_two(prod(n for (n, _) in islice(reversed(Counter(crates_id).most_common()), 3)))
