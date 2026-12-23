"""
Tests for the generator algorithms.
Run all tests from the project folder with: python -m unittest
"""

import unittest

from maze import PASSAGE, Maze

from generators import GENERATORS
from solvers.common import get_neighbors


def reachable_cells(maze):
    """All passage cells connected to maze.start (a BFS that never stops early)."""
    seen = {maze.start}
    queue = [maze.start]

    while queue:
        current = queue.pop()
        for neighbor in get_neighbors(maze, current):
            if neighbor not in seen:
                seen.add(neighbor)
                queue.append(neighbor)

    return seen


class GeneratorsTests(unittest.TestCase):
    def test_every_generator_makes_a_connected_maze(self):
        for name, generator in GENERATORS:
            with self.subTest(generator=name):
                maze = Maze(21, 21)
                maze.generate(generator)

                passages = {
                    (r, c)
                    for r in range(maze.rows)
                    for c in range(maze.cols)
                    if maze.grid[r][c] == PASSAGE
                }
                self.assertEqual(passages, reachable_cells(maze))
