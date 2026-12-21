from solvers.bfs import bfs
from solvers.dfs import dfs
from solvers.ucs import ucs
from solvers.greedy import greedy
from solvers.a_star import a_star

# Registry of selectable algorithms: (display name, function).
# Order matters: the first entry is the default and is bound to key 1,
# the second to key 2, and so on (up to 9).
ALGORITHMS = [
    ("BFS", bfs),
    ("DFS", dfs),
    ("UCS", ucs),
    ("GREEDY", greedy),
    ("A*", a_star),
]
