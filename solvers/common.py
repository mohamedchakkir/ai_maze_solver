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


def manhattan_distance(current, goal):
    """Grid distance between two cells, ignoring walls."""

    row_distance = abs(current[0] - goal[0])
    col_distance = abs(current[1] - goal[1])

    return row_distance + col_distance
