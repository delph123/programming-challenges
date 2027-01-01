from libs import *
from intcode import IntCode
import sys

# Parse input

program = [int(n) for n in read("input").split(",")]

if read.from_example:
    print_error("No example for this day.")
    sys.exit(0)

# Part 1

DIRECTIONS = {
    "north": Point.UDLR["^"],
    "south": Point.UDLR["v"],
    "east": Point.UDLR[">"],
    "west": Point.UDLR["<"],
}

REVERSED_DIRECTIONS = reversed_mapping(DIRECTIONS)

# For all these items, something really bad happens
EXCLUDED_ITEMS = {
    "photons",
    "escape pod",
    "infinite loop",
    "molten lava",
    "giant electromagnet",
}

PRESSURE_SENSITIVE_FLOOR = "== Pressure-Sensitive Floor =="
SECURITY_CHECKPOINT = "== Security Checkpoint =="


@dataclass
class Room:
    title: str
    desc: str
    doors: set[str]
    items: set[str]
    neighbors: dict[str, str]
    passed: bool
    result: str


class DroidAStar(AStar):
    def __init__(self, visited: dict[str, Room]):
        super().__init__(visit_closed=False)
        self.visited = visited

    def neighbors(self, node):
        if node not in self.visited:
            return []
        else:
            return self.visited[node].neighbors.values()


class Droid:
    def __init__(self):
        self.runner = IntCode(program, iter(self)).runner()
        self.frontier = deque()
        self.visited: dict[str, Room] = {}
        self.shortest_path = DroidAStar(self.visited)
        self.position = None
        self.items = set()

    def explore(self):
        self.visit()
        while len(self.frontier) > 0:
            target, command = self.frontier.popleft()
            s = self.shortest_path.solve(self.position, target)
            for a, b in pairwise(s.path()):
                self.visit(
                    next(d for d, v in self.visited[a].neighbors.items() if v == b)
                )
            self.visit(command)
            self.visited[target].neighbors[command] = self.position
            d = REVERSED_DIRECTIONS[-DIRECTIONS[command]]
            self.visited[self.position].neighbors[d] = target

            # When we arrive at the Pressure-Sensitive Floor we have finished exploring
            # and collected all items, we can now test the correct weight
            if self.position == PRESSURE_SENSITIVE_FLOOR:
                if not self.visited[PRESSURE_SENSITIVE_FLOOR].passed:
                    self.position = SECURITY_CHECKPOINT
                    result = self.pass_weighing_check()
                else:
                    result = self.visited[PRESSURE_SENSITIVE_FLOOR].result

                # Parse result to find the password for the main airlock
                pattern = r"You should be able to get in by typing (\d+) on the keypad at the main airlock"
                return re.search(pattern, result).group(1)

    def visit(self, command=None):
        instructions = self.send(command)
        room = self.parse(instructions)
        self.position = room.title
        if room.title in self.visited:
            return room
        self.visited[room.title] = room
        for d in room.doors:
            self.frontier.append((self.position, d))
        self.take_all_items()
        return room

    def send(self, command):
        self.command = command

        instructions = []
        instruction = ""
        for c in self.runner:
            if chr(c) == "\n":
                if instruction == "Command?":
                    return instructions
                instructions.append(instruction)
                instruction = ""
            else:
                instruction += chr(c)
        return instructions

    def parse(self, instructions: list[str]):
        title = instructions[3]
        desc = instructions[4]
        doors = set()
        if "Doors here lead:" in instructions:
            i = instructions.index("Doors here lead:") + 1
            while instructions[i].startswith("- "):
                doors.add(instructions[i][2:])
                i += 1
        items = set()
        if "Items here:" in instructions:
            i = instructions.index("Items here:") + 1
            while instructions[i].startswith("- "):
                items.add(instructions[i][2:])
                i += 1
        if title == PRESSURE_SENSITIVE_FLOOR:
            passed = not SECURITY_CHECKPOINT in instructions
            result = "\n".join(instructions[9:12]).strip()
        else:
            passed = None
            result = ""
        return Room(title, desc, doors, items, {}, passed, result)

    def take_all_items(self):
        for item in self.visited[self.position].items:
            if not item in EXCLUDED_ITEMS and not item in self.items:
                self.send(f"take {item}")
                self.items.add(item)

    def pass_weighing_check(self):
        direction = next(
            d
            for d, t in self.visited[SECURITY_CHECKPOINT].neighbors.items()
            if t == PRESSURE_SENSITIVE_FLOOR
        )
        items_combinations = powerset(self.items)
        for tested_items in items_combinations:
            for item in self.items:
                if item not in tested_items:
                    self.send(f"drop {item}")
            for item in tested_items:
                if item not in self.items:
                    self.send(f"take {item}")
            self.items = tested_items
            r = self.visit(direction)
            if r.passed:
                return r.result

    def __iter__(self):
        while True:
            yield from [ord(c) for c in self.command]
            yield ord("\n")


part_one(Droid().explore())
