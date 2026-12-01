from collections import deque


def BFS(maze):
    """Breadth-First Search"""

    queue = deque([maze.start])
    visited = {maze.start}
    parent = {}
    explored = []

    directions = [
        (-1, 0),  # Up
        (1, 0),  # Down
        (0, -1),  # Left
        (0, 1),  # Right
    ]

    while queue:
        current = queue.popleft()
        explored.append(current)

        if current == maze.goal:
            break

        for dr, dc in directions:
            new_row = current[0] + dr
            new_col = current[1] + dc
            neighbor = (new_row, new_col)

            if 0 <= new_row < maze.rows and 0 <= new_col < maze.cols:  # noqa: SIM102
                if maze.grid[new_row][new_col] == 0 and neighbor not in visited:
                    visited.add(neighbor)
                    parent[neighbor] = current
                    queue.append(neighbor)

    # Reconstrucu path
    path = []

    if maze.goal in explored:
        current = maze.goal

        while current != maze.start:
            path.append(current)
            current = parent[current]

        path.append(maze.start)
        path.reverse()

    return explored, path


def DFS(maze):
    """Depth-First Search"""

    stack = [maze.start]
    visited = {maze.start}
    parent = {}
    explored = []

    directions = [
        (-1, 0),  # Up
        (1, 0),  # Down
        (0, -1),  # Left
        (0, 1),  # Right
    ]

    while stack:
        current = stack.pop()
        explored.append(current)

        if current == maze.goal:
            break

        for dr, dc in directions:
            new_row = current[0] + dr
            new_col = current[1] + dc
            neighbor = (new_row, new_col)

            if 0 <= new_row < maze.rows and 0 <= new_col < maze.cols:  # noqa: SIM102
                if maze.grid[new_row][new_col] == 0 and neighbor not in visited:
                    visited.add(neighbor)
                    parent[neighbor] = current
                    stack.append(neighbor)

    # Reconstruct path
    path = []

    if maze.goal in explored:
        current = maze.goal

        while current != maze.start:
            path.append(current)
            current = parent[current]

        path.append(maze.start)
        path.reverse()

    return explored, path
