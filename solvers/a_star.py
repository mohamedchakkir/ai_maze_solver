import heapq
from itertools import count

from solvers.common import get_neighbors, reconstruct_path, manhattan_distance


def a_star(maze):
    """A* Search"""

    counter = count()

    frontier = [
        (
            manhattan_distance(maze.start, maze.goal),
            next(counter),
            maze.start,
        )
    ]

    parent = {}
    cost_so_far = {maze.start: 0}

    visited = set()
    explored = []

    while frontier:
        _, _, current = heapq.heappop(frontier)

        if current in visited:
            continue

        visited.add(current)
        explored.append(current)

        if current == maze.goal:
            break

        for neighbor in get_neighbors(maze, current):
            new_cost = cost_so_far[current] + 1

            if neighbor not in cost_so_far or new_cost < cost_so_far[neighbor]:
                cost_so_far[neighbor] = new_cost
                parent[neighbor] = current

                priority = new_cost + manhattan_distance(neighbor, maze.goal)

                heapq.heappush(frontier, (priority, next(counter), neighbor))

    return explored, reconstruct_path(parent, maze.start, maze.goal)
