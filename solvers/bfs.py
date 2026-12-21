from collections import deque

from solvers.common import get_neighbors, reconstruct_path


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
