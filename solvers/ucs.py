import heapq
from itertools import count

from solvers.common import get_neighbors, reconstruct_path


def ucs(maze):
    """Uniform-Cost Search"""

    counter = count()

    # Priority  queue: (cost, tie_breaker, cell)
    frontier = [(0, next(counter), maze.start)]

    visited = set()
    parent = {}
    cost_so_far = {maze.start: 0}
    explored = []

    while frontier:
        current_cost, _, current = heapq.heappop(frontier)

        if current in visited:
            continue

        visited.add(current)
        explored.append(current)

        if current == maze.goal:
            break

        for neighbor in get_neighbors(maze, current):
            new_cost = current_cost + 1

            if neighbor not in cost_so_far or new_cost < cost_so_far[neighbor]:
                cost_so_far[neighbor] = new_cost
                parent[neighbor] = current

                heapq.heappush(frontier, (new_cost, next(counter), neighbor))

    return explored, reconstruct_path(parent, maze.start, maze.goal)
