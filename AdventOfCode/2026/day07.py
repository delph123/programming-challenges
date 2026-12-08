from libs import *
from sympy import symbols, Eq, solve

# Parse input


def parse(name, instr):
    if len(instr) == 2:
        return (name, "at", Point(instr[1].split(",")), "")
    if len(instr) == 3:
        return (name, "from", Point(instr[0].split(",")), instr[2])
    return (name, "between", instr[1], instr[3])


location_instructions = [r.split(" is ") for r in read_lines("example")]
location_instructions = sorted(location_instructions)
location_instructions = [parse(l, pos.split()) for (l, pos) in location_instructions]

# Part 1


def coordinates(name):
    """
    This function is clearly overkill for part 1.
    It was my attempt for part 2 but it fails :(
    """
    coord = {}
    instructions = location_instructions[:]

    # Try to identify equivalencies (points at the same position)
    equiv = defaultdict(list)
    for n, instr, a, b in location_instructions[:]:
        row = (n, instr, a, b)
        if instr == "between":
            equiv[n].append(row)
            equiv[a].append(row)
            equiv[b].append(row)
    equiv = {n: row for (n, row) in equiv.items() if len(row) > 1}

    e = set()
    for n, eq_rows in equiv.items():
        for (n0, _, a0, b0), (n1, _, a1, b1) in pairwise(eq_rows):
            if n == n0 and n1 == n:
                cnt = Counter([a0, b0, a1, b1])
                if len(cnt) == 3:
                    _, (b2, _), (c2, _) = cnt.most_common()
                    e.add(tuple(sorted([b2, c2])))
            if n != n0 and n1 != n:
                cnt = Counter([n0, a0, b0, n1, a1, b1])
                if len(cnt) == 4:
                    _, _, (b2, _), (c2, _) = cnt.most_common()
                    e.add(tuple(sorted([b2, c2])))
    # Add equivalencies as additional instructions
    for a, b in e:
        instructions.append((a, "from", Point.ZERO, b))

    # Try to build the coordinates from the ground, up.
    while name not in coord:
        found = len(coord)
        remaining = []
        for n, instr, a, b in instructions:
            match instr:
                case "at":
                    coord[n] = a
                case "from":
                    if b in coord:
                        coord[n] = a + coord[b]
                    elif n in coord:
                        coord[b] = coord[n] - a
                    else:
                        remaining.append((n, instr, a, b))
                case "between":
                    if a in coord and b in coord:
                        coord[n] = (coord[a] + coord[b]) // 2
                    elif n in coord and a in coord:
                        coord[b] = 2 * coord[n] - coord[a]
                    elif n in coord and b in coord:
                        coord[a] = 2 * coord[n] - coord[b]
                    else:
                        remaining.append((n, instr, a, b))
        instructions = remaining
        if len(coord) == found:
            # no new coordinates found, exit
            break

    # Build an dict to easily access instructions related to a point
    nodes = defaultdict(list)
    for n, instr, a, b in instructions[:]:
        row = (n, instr, a, b)
        nodes[n].append(row)
        match instr:
            case "from":
                nodes[b].append(row)
            case "between":
                nodes[a].append(row)
                nodes[b].append(row)

    # This function tries to find the coordinates top-down (from the objective)
    def find_coord(tgt, excl):
        if tgt in coord:
            return coord[tgt]

        for n, instr, a, b in nodes[tgt]:
            try:
                match instr:
                    case "from":
                        if n in excl or b in excl:
                            continue
                        if n == tgt:
                            x = find_coord(b, excl | {tgt})
                            coord[tgt] = a + x
                        else:
                            x = find_coord(n, excl | {tgt})
                            coord[tgt] = x - a
                    case "between":
                        if n in excl or a in excl or b in excl:
                            continue
                        if n == tgt:
                            x = find_coord(a, excl | {tgt})
                            y = find_coord(b, excl | {tgt})
                            coord[tgt] = (x + y) // 2
                        elif a == tgt:
                            x = find_coord(n, excl | {tgt})
                            y = find_coord(b, excl | {tgt})
                            coord[tgt] = 2 * x - y
                        else:
                            x = find_coord(n, excl | {tgt})
                            y = find_coord(a, excl | {tgt})
                            coord[tgt] = 2 * x - y
                return coord[tgt]
            except ValueError as e:
                print(f"{tgt} -> not found: {e}")

        raise ValueError(tgt)

    return find_coord(name, set())


part_one(coordinates("SHOVEL").coordinates(), sep=",")

# Part 2


def coordinates_p2(name):
    """
    Find "X" by solving the system of equations with SymPy, for x and y coordinates.
    """
    eqs_x = []
    eqs_y = []
    syms = {}

    for n, instr, a, b in location_instructions[:]:
        match instr:
            case "at":
                if n not in syms:
                    syms[n] = symbols(n)
                eqs_x.append(Eq(syms[n], a.x))
                eqs_y.append(Eq(syms[n], a.y))
            case "from":
                if n not in syms:
                    syms[n] = symbols(n)
                if b not in syms:
                    syms[b] = symbols(b)
                eqs_x.append(Eq(syms[n], a.x + syms[b]))
                eqs_y.append(Eq(syms[n], a.y + syms[b]))
            case "between":
                if n not in syms:
                    syms[n] = symbols(n)
                if a not in syms:
                    syms[a] = symbols(a)
                if b not in syms:
                    syms[b] = symbols(b)
                eqs_x.append(Eq(syms[a] + syms[b], 2 * syms[n]))
                eqs_y.append(Eq(syms[a] + syms[b], 2 * syms[n]))

    r_x = solve(eqs_x, list(syms.values()))
    r_y = solve(eqs_y, list(syms.values()))

    return (r_x[syms[name]], r_y[syms[name]])


part_two(coordinates_p2("X" if not read.from_example else "SHOVEL"), sep=",")
