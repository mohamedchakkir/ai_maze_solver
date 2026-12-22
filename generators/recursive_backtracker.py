import random

from generators.common import get_unvisited_neighbors
from maze import PASSAGE, CARVE, BACKTRACK


def recursive_backtracker(maze):
    """Recursive Backtracker (randomized depth-first carving)"""

    maze.grid = maze.create_empty_grid()

    start = (1, 1)

    visited = set()

    stack = [start]

    visited.add(start)
    maze.grid[start[0]][start[1]] = PASSAGE

    maze.generation_steps = [(CARVE, (start,))]

    while stack:
        current = stack[-1]

        neighbors = get_unvisited_neighbors(maze, current, visited)

        if neighbors:
            neighbor = random.choice(neighbors)

            wall_row = (current[0] + neighbor[0]) // 2
            wall_col = (current[1] + neighbor[1]) // 2

            maze.grid[wall_row][wall_col] = PASSAGE
            maze.grid[neighbor[0]][neighbor[1]] = PASSAGE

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
