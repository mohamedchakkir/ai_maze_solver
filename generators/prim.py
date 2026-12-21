import random

from generators.common import get_unvisited_neighbors
from maze import PASSAGE, CARVE


def prim(maze):
    """Randomized Prim's algorithm (grows from a random frontier)"""

    # 1. Create the grid filled with walls
    maze.grid = maze.create_empty_grid()

    # 2. Carve the starting cell and put it in the maze
    start = (1, 1)
    in_maze = {start}
    maze.grid[start[0]][start[1]] = PASSAGE

    # 3. Start recording the steps for the animation
    maze.generation_steps = [(CARVE, (start,))]

    # 4. The frontier : cells next to the maze that are not part of it yet.
    # `in_frontier` is a set copy so "is it already there?" is fast.

    frontier = get_unvisited_neighbors(maze, start, in_maze)
    in_frontier = set(frontier)

    while frontier:
        # 5. Take a random cell out of the frontier
        cell = frontier.pop(random.randrange(len(frontier)))
        in_frontier.remove(cell)

        # 6. Find the cells around it that are already in the maze.
        # With an empty visited set, get_unvisited_neighbors() returns ALL neighbors, so we filter those down to the ones in the maze.

        connected = [
            neighbor
            for neighbor in get_unvisited_neighbors(maze, cell, set())
            if neighbor in in_maze
        ]
        neighbor = random.choice(connected)

        # 7. Carve the wall between them, then the cell itself
        wall_row = (cell[0] + neighbor[0]) // 2
        wall_col = (cell[1] + neighbor[1]) // 2
        maze.grid[wall_row][wall_col] = PASSAGE
        maze.grid[cell[0]][cell[1]] = PASSAGE

        in_maze.add(cell)
        maze.generation_steps.append((CARVE, ((wall_row, wall_col), cell)))

        # 8. The new cell's outside neighbors join the frontier (no duplicates)
        for new_cell in get_unvisited_neighbors(maze, cell, in_maze):
            if new_cell not in in_frontier:
                frontier.append(new_cell)
                in_frontier.add(new_cell)
