def get_unvisited_neighbors(maze, current, visited):
    """Cells two steps from current, inside the grid and not in visited."""

    neighbors = []
    row, col = current

    directions = [
        (-2, 0),  # Up
        (2, 0),  # Down
        (0, -2),  # Left
        (0, 2),  # Right
    ]

    for dr, dc in directions:
        new_row = dr + row
        new_col = dc + col

        # Check if the neighbor is within bounds and not visited
        if (
            0 < new_row < maze.rows
            and 0 < new_col < maze.cols
            and (new_row, new_col) not in visited
        ):
            neighbors.append((new_row, new_col))

    return neighbors
