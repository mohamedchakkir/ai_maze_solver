import random

from generators.common import get_unvisited_neighbors
from maze import PASSAGE, CARVE, BACKTRACK


def recursive_backtracker(maze):
    """Recursive Backtracker (randomized depth-first carving)"""

    # 1. Create the grid filled with walls
    maze.grid = maze.create_empty_grid()

    # 2. Choose the starting cell
    start = (1, 1)

    # 3. Create an empty visited set
    visited = set()

    # 4. Create a stack containing the starting cell
    stack = [start]

    # 5. Mark the starting cell as visited and as a passage
    visited.add(start)
    maze.grid[start[0]][start[1]] = PASSAGE

    # 6. Start recording the steps for the animation
    maze.generation_steps = [(CARVE, (start,))]

    while stack:
        current = stack[-1]

        neighbors = get_unvisited_neighbors(maze, current, visited)

        if neighbors:
            neighbor = random.choice(neighbors)

            # Calculate the wall between current and neighbor
            wall_row = (current[0] + neighbor[0]) // 2
            wall_col = (current[1] + neighbor[1]) // 2

            # Carve the wall and the new passage
            maze.grid[wall_row][wall_col] = PASSAGE
            maze.grid[neighbor[0]][neighbor[1]] = PASSAGE

            # Mark the new cell and continue exploring
            visited.add(neighbor)
            stack.append(neighbor)
            maze.generation_steps.append(
                (CARVE, ((wall_row, wall_col), neighbor))
            )

        else:
            # No unvisited neighbours: backtrack
            finished = stack.pop()

            if stack:
                # Also un-highlight the wall we came through
                previous = stack[-1]
                wall_row = (finished[0] + previous[0]) // 2
                wall_col = (finished[1] + previous[1]) // 2
                maze.generation_steps.append(
                    (BACKTRACK, (finished, (wall_row, wall_col)))
                )
            else:
                maze.generation_steps.append((BACKTRACK, (finished,)))
