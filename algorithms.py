from collections import deque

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


# Registry of selectable algorithms: (display name, function).
# Order matters: the first entry is the default and is bound to key 1,
# the second to key 2, and so on (up to 9).
ALGORITHMS = [
    ("BFS", bfs),
    ("DFS", dfs),
]
