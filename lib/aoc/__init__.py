# Import some utilities
from lib.tools import *
from lib.math import *
from lib.grid import Point, Grid
from lib.graph import Graph, group_adjacent, adjacent, group_by_distance
from lib.astar import AStar

# Import advent of code tooling
from lib.aoc.printing import part_one, part_two, preview, print_error
from lib.aoc.parsing import read, read_lines, read_grid
from lib.aoc.parsing import create_matcher, split_or_duplicate

# Useful tools from standard library
import re
from collections import deque, Counter, defaultdict
from itertools import count, accumulate, batched, groupby, islice, pairwise, zip_longest
from itertools import product, permutations, combinations, combinations_with_replacement
from functools import cache, reduce, cmp_to_key, partial, total_ordering
from operator import itemgetter, attrgetter
from math import sqrt, prod, floor, ceil, copysign, gcd, lcm
from hashlib import md5
from dataclasses import dataclass, field, InitVar
from copy import deepcopy
