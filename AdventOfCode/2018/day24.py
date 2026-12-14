from libs import *

# Parse input


@dataclass
class FightingGroup:
    number = 0
    units: int
    hit_points: int
    attack_damage: int
    attack_kind: str
    initiative: int
    special: InitVar[str]
    group_number: int = 0
    immunities: set[str] = field(default_factory=set)
    weaknesses: set[str] = field(default_factory=set)

    def __post_init__(self, special):
        self.group_number = FightingGroup.number
        FightingGroup.number += 1
        for s in special[2:-2].split("; "):
            if s.startswith("weak to "):
                self.weaknesses = set(s[8:].split(", "))
            if s.startswith("immune to "):
                self.immunities = set(s[10:].split(", "))

    def effective_power(self):
        return self.units * self.attack_damage


matcher = create_matcher(
    [
        (
            "{int} units each with {int} hit points{str*}with an attack that does {int} {str} damage at initiative {int}",
            (0, 1, 3, 4, 5, 2),
        )
    ]
)

immune_system, infection = read("example").split("\n\n")

immune_system = [FightingGroup(*matcher(l)) for l in immune_system.splitlines()[1:]]
infection = [FightingGroup(*matcher(l)) for l in infection.splitlines()[1:]]

# Part 1


def damage(attacker: FightingGroup, defender: FightingGroup):
    multiplier = 1
    if attacker.attack_kind in defender.immunities:
        multiplier = 0
    if attacker.attack_kind in defender.weaknesses:
        multiplier = 2
    return attacker.effective_power() * multiplier


def target_selection(attackers: list[FightingGroup], defenders: list[FightingGroup]):
    remaining = {d.group_number for d in defenders}
    targets = {}
    for g in sorted(
        attackers, key=lambda a: (a.effective_power(), a.initiative), reverse=True
    ):
        c = sorted(
            [d for d in defenders if d.group_number in remaining],
            key=lambda d: (damage(g, d), d.effective_power(), d.initiative),
            reverse=True,
        )
        if len(c) > 0 and damage(g, c[0]) > 0:
            targets[g.group_number] = c[0]
            remaining.remove(c[0].group_number)
    return targets


def attack(
    immune_system: list[FightingGroup],
    infection: list[FightingGroup],
    targets: dict[int, FightingGroup],
):
    for g in sorted(
        immune_system[:] + infection[:], key=lambda g: g.initiative, reverse=True
    ):
        if g.group_number in targets and g.units > 0:
            t = targets[g.group_number]
            t.units -= damage(g, t) // t.hit_points
            if t.units < 0:
                t.units = 0
    return (
        [g for g in immune_system if g.units > 0],
        [g for g in infection if g.units > 0],
    )


def fight(immune_system, infection):
    u = 0
    units = sum(g.units for g in immune_system) + sum(g.units for g in infection)
    while len(immune_system) > 0 and len(infection) > 0 and u != units:
        u = units
        targets = target_selection(immune_system, infection)
        targets |= target_selection(infection, immune_system)
        immune_system, infection = attack(immune_system, infection, targets)
        units = sum(g.units for g in immune_system) + sum(g.units for g in infection)
    return immune_system, infection


part_one(sum(g.units for g in flatten(fight(*deepcopy((immune_system, infection))))))

# Part 2


def min_boost(immune_system, infection):
    def boost(defenders: list[FightingGroup], value):
        dg = deepcopy(defenders)
        for g in dg:
            g.attack_damage += value
        return dg

    @cache
    def outcome(b):
        ims, inf = fight(boost(immune_system, b), deepcopy(infection))
        if len(ims) > 0 and len(inf) == 0:
            return "Immune System"
        elif len(ims) == 0 and len(inf) > 0:
            return "Infection"
        else:
            return "Tie"

    def bisect_ignoring_ties(seq: Sequence, ignored):
        if not seq:
            return -1
        i = (len(seq) - 1) // 2
        offset = 0
        while seq[i] in ignored and offset < len(seq):
            offset += 1
            if offset % 2 == 0:
                i = (len(seq) + offset - 1) // 2
            else:
                i = (len(seq) - offset - 2) // 2
        v = outcome(seq[i])
        if v == "Infection":
            e = len(seq)
            while seq[e - 1] in ignored:
                e -= 1
            i2 = bisect_ignoring_ties(seq[i + 1 : e], ignored)
            return i + 1 + i2 if i2 >= 0 else -1
        elif v == "Immune System":
            s = 0
            while seq[s] in ignored:
                s += 1
            if s == i:
                return i
            return bisect_ignoring_ties(seq[s : i + 1], ignored)
        else:
            s = 0
            while seq[s] in ignored:
                s += 1
            e = len(seq)
            while seq[e - 1] in ignored:
                e -= 1
            return bisect_ignoring_ties(seq[s:e], ignored | {seq[i]})

    b = bisect_ignoring_ties(range(1000000), set())
    return fight(boost(immune_system, b), deepcopy(infection))


part_two(sum(g.units for g in min_boost(immune_system, infection)[0]))
