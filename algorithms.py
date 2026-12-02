import heapq
from collections import deque
from itertools import count

from maze import PASSAGE

DIRECTIONS = [
    (-1, 0),  # Up
    (1, 0),  # Down
    (0, -1),  # Left
    (0, 1),  # Right
]


def get_neighbors(maze, cell):
    """Return the open cells next to `cell` (inside the grid, not a wall)."""
    row, col = cell
    neighbors = []

    for dr, dc in DIRECTIONS:
        new_row = row + dr
        new_col = col + dc

        if (
            0 <= new_row < maze.rows
            and 0 <= new_col < maze.cols
            and maze.grid[new_row][new_col] == PASSAGE
        ):
            neighbors.append((new_row, new_col))

    return neighbors


def reconstruct_path(parent, start, goal):
    """Walk the parent links back from goal to start. Returns [] if goal was not reached."""
    if goal != start and goal not in parent:
        return []

    path = []
    current = goal

    while current != start:
        path.append(current)
        current = parent[current]

    path.append(start)
    path.reverse()
    return path


def bfs(maze):
    """Breadth-First Search"""

    queue = deque([maze.start])
    visited = {maze.start}
    parent = {}
    explored = []

    while queue:
        current = queue.popleft()
        explored.append(current)

        if current == maze.goal:
            break

        for neighbor in get_neighbors(maze, current):
            if neighbor not in visited:
                visited.add(neighbor)
                parent[neighbor] = current
                queue.append(neighbor)

    return explored, reconstruct_path(parent, maze.start, maze.goal)


def dfs(maze):
    """Depth-First Search"""

    stack = [maze.start]
    visited = {maze.start}
    parent = {}
    explored = []

    while stack:
        current = stack.pop()
        explored.append(current)

        if current == maze.goal:
            break

        for neighbor in get_neighbors(maze, current):
            if neighbor not in visited:
                visited.add(neighbor)
                parent[neighbor] = current
                stack.append(neighbor)

    return explored, reconstruct_path(parent, maze.start, maze.goal)


def ucs(maze):
    """Uniform-Cost Search"""

    counter = count()

    # Priority  queue: (cost, tie_breaker, cell)
    frontier = [(0, next(counter), maze.start)]

    visited = set()
    parent = {}
    cost_so_far = {maze.start: 0}
    explored = []

    while frontier:
        current_cost, _, current = heapq.heappop(frontier)

        if current in visited:
            continue

        visited.add(current)
        explored.append(current)

        if current == maze.goal:
            break

        for neighbor in get_neighbors(maze, current):
            new_cost = current_cost + 1

            if neighbor not in cost_so_far or new_cost < cost_so_far[neighbor]:
                cost_so_far[neighbor] = new_cost
                parent[neighbor] = current

                heapq.heappush(frontier, (new_cost, next(counter), neighbor))

    return explored, reconstruct_path(parent, maze.start, maze.goal)


def manhattan_distance(current, goal):
    row_distance = abs(current[0] - goal[0])
    col_distance = abs(current[1] - goal[1])

    return row_distance + col_distance


def greedy_best_first_search(maze):
    """Greedy Best-First Search"""

    counter = count()

    frontier = [(manhattan_distance(maze.start, maze.goal), next(counter), maze.start)]

    visited = {maze.start}
    parent = {}
    explored = []

    while frontier:
        _, _, current = heapq.heappop(frontier)

        explored.append(current)

        if current == maze.goal:
            break

        for neighbor in get_neighbors(maze, current):
            if neighbor not in visited:
                visited.add(neighbor)
                parent[neighbor] = current

                priority = manhattan_distance(neighbor, maze.goal)

                heapq.heappush(frontier, (priority, next(counter), neighbor))

    return explored, reconstruct_path(parent, maze.start, maze.goal)


def a_star(maze):
    """A* Search"""

    counter = count()

    frontier = [
        (
            manhattan_distance(maze.start, maze.goal),
            next(counter),
            maze.start,
        )
    ]

    parent = {}
    cost_so_far = {maze.start: 0}

    visited = set()
    explored = []

    while frontier:
        _, _, current = heapq.heappop(frontier)

        if current in visited:
            continue

        visited.add(current)
        explored.append(current)

        if current == maze.goal:
            break

        for neighbor in get_neighbors(maze, current):
            new_cost = cost_so_far[current] + 1

            if neighbor not in cost_so_far or new_cost < cost_so_far[neighbor]:
                cost_so_far[neighbor] = new_cost
                parent[neighbor] = current

                priority = new_cost + manhattan_distance(neighbor, maze.goal)

                heapq.heappush(frontier, (priority, next(counter), neighbor))

    return explored, reconstruct_path(parent, maze.start, maze.goal)


# Registry of selectable algorithms: (display name, function).
# Order matters: the first entry is the default and is bound to key 1,
# the second to key 2, and so on (up to 9).
ALGORITHMS = [
    ("BFS", bfs),
    ("DFS", dfs),
    ("UCS", ucs),
    ("GREEDY", greedy_best_first_search),
    ("A*", a_star),
]
