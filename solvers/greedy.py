import heapq
from itertools import count

from solvers.common import get_neighbors, reconstruct_path, manhattan_distance


def greedy(maze):
    """Greedy Best-First Search"""

    counter = count()

    frontier = [(manhattan_distance(maze.start, maze.goal), next(counter), maze.start)]

    visited = {maze.start}
    parent = {}
    explored = []

    while frontier:
        _, _, current = heapq.heappop(frontier)

        explored.append(current)

        if current == maze.goal:
            break

        for neighbor in get_neighbors(maze, current):
            if neighbor not in visited:
                visited.add(neighbor)
                parent[neighbor] = current

                priority = manhattan_distance(neighbor, maze.goal)

                heapq.heappush(frontier, (priority, next(counter), neighbor))

    return explored, reconstruct_path(parent, maze.start, maze.goal)
