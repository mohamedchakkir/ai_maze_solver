import random

from generators.common import get_unvisited_neighbors
from maze import BACKTRACK, PASSAGE, WALL


def braid(maze, ratio):
    """Open a wall at a share (`ratio`, 0 to 1) of dead ends, creating loops."""

    for row in range(1, maze.rows, 2):
        for col in range(1, maze.cols, 2):
            closed, openings = [], 0

            for neighbor in get_unvisited_neighbors(maze, (row, col), set()):
                wall = ((row + neighbor[0]) // 2, (col + neighbor[1]) // 2)
                if maze.grid[wall[0]][wall[1]] == WALL:
                    closed.append(wall)
                else:
                    openings += 1

            if openings == 1 and closed and random.random() < ratio:
                wall_row, wall_col = random.choice(closed)
                maze.grid[wall_row][wall_col] = PASSAGE
                maze.generation_steps.append(
                    (BACKTRACK, ((wall_row, wall_col),)))
