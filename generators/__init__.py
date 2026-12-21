from generators.prim import prim
from generators.recursive_backtracker import recursive_backtracker

# Registry of selectable maze generation algorithms: (display name, function).

GENERATORS = [
    ("Recursive Backtracker", recursive_backtracker),
    ("Prim's", prim)
]
