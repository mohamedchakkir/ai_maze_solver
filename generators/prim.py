import random

from generators.common import get_unvisited_neighbors
from maze import PASSAGE, CARVE


def prim(maze):
    """Randomized Prim's algorithm (grows from a random frontier)"""

    maze.grid = maze.create_empty_grid()

    start = (1, 1)
    in_maze = {start}
    maze.grid[start[0]][start[1]] = PASSAGE

    maze.generation_steps = [(CARVE, (start,))]

    # `in_frontier`mirrors `frontier` so "is it already there?" is fast.
    frontier = get_unvisited_neighbors(maze, start, in_maze)
    in_frontier = set(frontier)

    while frontier:
        cell = frontier.pop(random.randrange(len(frontier)))
        in_frontier.remove(cell)

        # With an empty visited set this returns ALL neighbors, so filter to the maze.
        connected = [
            neighbor
            for neighbor in get_unvisited_neighbors(maze, cell, set())
            if neighbor in in_maze
        ]

        # Every frontier cell touches the maze, so `connected` is never empty.
        neighbor = random.choice(connected)

        wall_row = (cell[0] + neighbor[0]) // 2
        wall_col = (cell[1] + neighbor[1]) // 2
        maze.grid[wall_row][wall_col] = PASSAGE
        maze.grid[cell[0]][cell[1]] = PASSAGE

        in_maze.add(cell)
        maze.generation_steps.append((CARVE, ((wall_row, wall_col), cell)))

        for new_cell in get_unvisited_neighbors(maze, cell, in_maze):
            if new_cell not in in_frontier:
                frontier.append(new_cell)
                in_frontier.add(new_cell)
