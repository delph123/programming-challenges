import sys
import inspect
import re
from typing import Literal
from pathlib import Path
from functools import partial
from ..tools import replace_all, multi_replace
from ..grid import Grid


def sanitized(
    text: str,
    replace: list[tuple[str, str]] | None = None,
    ignore: list[str] | None = None,
):
    text = text.rstrip()
    if ignore is not None:
        text = replace_all(ignore, "", text)
    if replace is not None:
        text = multi_replace(replace, text)
    return text


def read(
    version: Literal["e", "i", "example", "input"] | str,
    replace: list[tuple[str, str]] | None = None,
    ignore: list[str] | None = None,
):
    # Read file name from calling file (using the caller's stack frame)
    frame = inspect.currentframe().f_back
    while "__file__" not in frame.f_locals:
        frame = frame.f_back
    calling_path = Path(frame.f_locals["__file__"])

    # Parse file path to detect day & year
    year = int(calling_path.parts[-2])
    day = int(calling_path.stem[3:])

    print(f"\x1b[30;33m--- Advent of Code {year} - Day {day} ---\x1b[0m")

    if len(sys.argv) >= 2 and sys.argv[1]:
        print("\x1b[30;43m INFO \x1b[0m Reading from", sys.argv[1])
        read.from_example = "example" in sys.argv[1]
        input_file = sys.argv[1]
    elif version.startswith("e"):
        print("\x1b[30;41m /!\\ \x1b[0m Reading from example")
        read.from_example = True
        input_file = (
            calling_path.parent / "examples" / calling_path.with_suffix(".in").name
        )
    else:
        read.from_example = False
        input_file = (
            calling_path.parent / "inputs" / calling_path.with_suffix(".in").name
        )

    return sanitized(open(input_file).read(), replace=replace, ignore=ignore)


def read_lines(
    version: Literal["e", "i", "example", "input"] | str,
    replace: list[tuple[str, str]] | None = None,
    ignore: list[str] | None = None,
):
    return read(version, replace=replace, ignore=ignore).splitlines()


def read_grid(version: Literal["e", "i", "example", "input"] | str, cell_format=str):
    return Grid([[cell_format(c) for c in row] for row in read_lines(version)])


def transform(pattern, groups):
    if isinstance(pattern, str):
        return pattern
    else:
        container = type(pattern)
        return container(
            groups[g] if isinstance(g, int) else transform(g, groups) for g in pattern
        )


def create_matcher(rules: list[tuple[str, any]]):
    """Basic matcher for parsing input files."""
    regexes = [
        (
            re.compile(
                rule.replace("{int}", "(-?\d+)")
                .replace("{str}", "([^ ]+)")
                .replace("{str*}", "(.+)")
            ),
            re.findall(r"\{([^{]+)\}", rule),
            partial(transform, pattern),
        )
        for rule, pattern in rules
    ]

    def matcher(text):
        for regex, types, transform in regexes:
            if m := regex.fullmatch(text):
                groups = [
                    int(g) if t == "int" else g for g, t in zip(m.groups(), types)
                ]
                return transform(groups)
        return text

    return matcher


def split_or_duplicate(text, sep):
    r = text.split(sep)
    if len(r) == 1:
        return [r[0], r[0]]
    else:
        return r
