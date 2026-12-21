from solvers.common import get_neighbors, reconstruct_path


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
