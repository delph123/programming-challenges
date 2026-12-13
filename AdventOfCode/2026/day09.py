from libs import *

# Parse input

mainboard = read_grid("example")

# Part 1

TO_TILE = {
    "^v": "|",
    "<>": "-",
    "v>": "F",
    "v<": "7",
    "^>": "L",
    "^<": "J",
}

CONNECTABLE = {
    "|": {"^", "v"},
    "-": {"<", ">"},
    "F": {"<", "^"},
    "7": {">", "^"},
    "L": {"<", "v"},
    "J": {">", "v"},
    ".": {"^", "v", "<", ">"},
    "#": set(),
}

VISITABLE = {
    "|": {Point.UDLR["^"], Point.UDLR["v"]},
    "-": {Point.UDLR["<"], Point.UDLR[">"]},
    "F": {Point.UDLR["v"], Point.UDLR[">"]},
    "7": {Point.UDLR["v"], Point.UDLR["<"]},
    "L": {Point.UDLR["^"], Point.UDLR[">"]},
    "J": {Point.UDLR["^"], Point.UDLR["<"]},
}

PRINT_TIME = {
    "|": 2,
    "-": 3,
    "F": 5,
    "7": 7,
    "L": 11,
    "J": 13,
}


def repair(board: Grid):
    """
    Direct repair: only repair tiles with direct deduction.
    """
    m = True
    while m:
        m = False
        for pos in board:
            if board[pos] != ".":
                continue
            # Check what could be connected
            conn = [
                d
                for (d, p) in Point.UDLR.items()
                if pos + p in board and d in CONNECTABLE[board[pos + p]]
            ]
            if len(conn) < 2:
                raise ValueError
            if len(conn) == 2:
                board[pos] = TO_TILE["".join(conn)]
                m = True
                continue
            # Keep only forced connections (surrounding non-".")
            conn = [d for d in conn if board[pos + Point.UDLR[d]] != "."]
            if len(conn) == 2:
                board[pos] = TO_TILE["".join(conn)]
                m = True

    return board


def estimate_print_time(board):
    return sum(
        PRINT_TIME[board[pos]] * (1 + 1000 * pos.x + pos.y)
        for pos in board
        if board[pos] not in ".#"
    )


part_one(estimate_print_time(repair(mainboard.copy())))

# Part 2


def check_short_cycle(board, start):
    visited = set()
    pos = start
    while True:
        visited.add(pos)
        n = [
            pos + d
            for d in VISITABLE[board[pos]]
            if pos + d in board and pos + d not in visited and board[pos + d] != "."
        ]
        if len(n) == 0:
            break
        pos = n[0]
    # A cycle cannot be of size less than 4
    if len(visited) >= 4 and start in [pos + d for d in VISITABLE[board[pos]]]:
        raise ValueError("loop is not maximal")


def repair_p2(board):
    """
    Shallow repair: repair tiles with one level deep deduction.
    """
    # Use repair from first step to repair all forced repairs
    board = repair(board)

    # Now, for each tile with multiple choices check each choice and make sure
    # it does not create small cycles. If it does, the choices can be restricted
    # and if only a single choice is left, we have a decision for the tile.
    m = True
    while m:
        m = False
        for pos in board:
            if board[pos] != ".":
                continue

            conn = [
                d
                for (d, p) in Point.UDLR.items()
                if pos + p in board and d in CONNECTABLE[board[pos + p]]
            ]
            forced_conn = [d for d in conn if board[pos + Point.UDLR[d]] != "."]

            conn_set = [a + b for (a, b) in combinations(conn, 2)]
            if len(forced_conn) == 1:
                conn_set = [c for c in conn_set if forced_conn[0] in c]

            ok_conns = set(conn_set)

            for conn in conn_set:
                try:
                    b2 = board.copy()
                    # Try this connection for the tile
                    b2[pos] = TO_TILE[conn]
                    # Repair every tile that becomes forced now (the reparation process
                    # could detect issues when a tile cannot be connected anymore)
                    b2 = repair(b2)
                    # Then, check short cylces
                    check_short_cycle(b2, pos)
                except:
                    ok_conns.remove(conn)

            if len(ok_conns) == 1:
                # We've got a decision: write it in the official board
                m = True
                c = next(iter(ok_conns))
                board[pos] = TO_TILE[c]
                repair(board)

    return board


def full_repair(board, start, exclude):
    """
    Deep repair: repair tiles with any level of deduction.
    """
    trace_size = len(board) - board.count("#")
    visited = set(exclude)
    pos = start
    while board[pos] != ".":
        visited.add(pos)
        try:
            pos = next(
                pos + d
                for d in VISITABLE[board[pos]]
                if pos + d in board and pos + d not in visited
            )
        except StopIteration:
            if len(visited) == trace_size:
                return board
            else:
                raise ValueError("not found")

    conn = [
        d
        for (d, p) in Point.UDLR.items()
        if pos + p in board and d in CONNECTABLE[board[pos + p]]
    ]
    forced_conn = [d for d in conn if board[pos + Point.UDLR[d]] != "."]

    conn_set = [a + b for (a, b) in combinations(conn, 2)]
    if len(forced_conn) == 1:
        conn_set = [c for c in conn_set if forced_conn[0] in c]

    for conn in conn_set:
        try:
            b2 = board.copy()
            b2[pos] = TO_TILE[conn]
            b2 = repair(b2)
            return full_repair(b2, pos, visited)
        except:
            pass
    raise ValueError("not found")


part_two(estimate_print_time(full_repair(repair_p2(mainboard), Point.ZERO, set())))
