from libs import *

# Parse input

reactions = [l.split(" => ") for l in read_lines("example")]
reactions = {b.split()[1]: (int(b.split()[0]), a.split(", ")) for a, b in reactions}
reactions = {
    k: (n, {v.split()[1]: int(v.split()[0]) for v in l})
    for (k, (n, l)) in reactions.items()
}

# Part 1


@cache
def depth(ing):
    if ing == "ORE":
        return 0
    return max(depth(l) for l in reactions[ing][1]) + 1


def ores(ingredients: Counter):
    m = max(depth(ing) for ing in ingredients)
    if m == 0:
        return ingredients["ORE"]
    ing_max = Counter({ing: qty for ing, qty in ingredients.items() if depth(ing) == m})
    sub_ings = ingredients - ing_max
    for ing, qty in ing_max.items():
        sub_ings += Counter(
            {i: ceil(qty / reactions[ing][0]) * q for i, q in reactions[ing][1].items()}
        )
    return ores(sub_ings)


part_one(ores(Counter({"FUEL": 1})))

# Part 2


def max_fuel_amount(ores_qty):
    idx_min_fuel_above = bisect(
        range(1, ores_qty),
        True,
        key=lambda p: ores(Counter({"FUEL": p})) > ores_qty,
        smallest=True,
    )
    return range(1, ores_qty)[idx_min_fuel_above] - 1


part_two(max_fuel_amount(1000000000000))
