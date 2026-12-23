"""
Tests for the search algorithms.
Run with:  python -m unittest test    
"""

import itertools
import random
import unittest

from solvers import ALGORITHMS
from solvers.bfs import bfs
from solvers.common import get_neighbors, reconstruct_path

from maze import PASSAGE, WALL, Maze

from generators import GENERATORS
from generators.recursive_backtracker import recursive_backtracker

from search_state import SearchState

SEEDS = range(20)


def maze_from_rows(*rows):
    """Build a Maze from strings: '#' = wall, '.' = passage. Start/goal = corners."""
    maze = Maze(len(rows), len(rows[0]))
    maze.grid = [[WALL if ch == "#" else PASSAGE for ch in row]
                 for row in rows]
    return maze


def generated_maze(seed, size=21):
    random.seed(seed)
    maze = Maze(size, size)
    maze.generate(recursive_backtracker)
    return maze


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


class AlgorithmTests(unittest.TestCase):
    def assert_valid_path(self, maze, path):
        self.assertEqual(path[0], maze.start)
        self.assertEqual(path[-1], maze.goal)
        self.assertEqual(len(path), len(set(path)), "path visits a cell twice")
        for row, col in path:
            self.assertEqual(
                maze.grid[row][col], PASSAGE, f"path goes through wall {(row, col)}"
            )
        for (r1, c1), (r2, c2) in itertools.pairwise(path):
            self.assertEqual(abs(r1 - r2) + abs(c1 - c2),
                             1, "path jumps between cells")

    def test_every_algorithm_finds_a_valid_path(self):
        for name, algorithm in ALGORITHMS:
            for seed in SEEDS:
                with self.subTest(algorithm=name, seed=seed):
                    maze = generated_maze(seed)
                    explored, path = algorithm(maze)
                    self.assert_valid_path(maze, path)
                    self.assertEqual(explored[0], maze.start)
                    self.assertEqual(explored[-1], maze.goal)

    def test_blocked_goal_gives_empty_path(self):
        maze = maze_from_rows(
            "..#",
            ".##",
            "##.",
        )
        for name, algorithm in ALGORITHMS:
            with self.subTest(algorithm=name):
                explored, path = algorithm(maze)
                self.assertEqual(path, [])
                self.assertNotIn(maze.goal, explored)

    def test_start_equals_goal(self):
        maze = maze_from_rows("...", "...", "...")
        maze.goal = maze.start
        for name, algorithm in ALGORITHMS:
            with self.subTest(algorithm=name):
                explored, path = algorithm(maze)
                self.assertEqual(path, [maze.start])
                self.assertEqual(explored, [maze.start])

    def test_bfs_finds_shortest_path_in_open_grid(self):
        # With no walls the shortest route is the Manhattan distance: 4 + 4 moves
        maze = maze_from_rows(*["....."] * 5)
        _, path = bfs(maze)
        self.assertEqual(len(path) - 1, 8)

    def test_get_neighbors_skips_walls_and_edges(self):
        maze = maze_from_rows(
            ".#.",
            "...",
            "...",
        )
        self.assertEqual(sorted(get_neighbors(maze, (0, 0))), [(1, 0)])
        self.assertEqual(sorted(get_neighbors(maze, (1, 1))),
                         [(1, 0), (1, 2), (2, 1)])

    def test_reconstruct_path(self):
        parent = {(0, 1): (0, 0), (0, 2): (0, 1)}
        self.assertEqual(
            reconstruct_path(parent, (0, 0), (0, 2)), [(0, 0), (0, 1), (0, 2)]
        )
        self.assertEqual(reconstruct_path(parent, (0, 0), (5, 5)), [])
        self.assertEqual(reconstruct_path({}, (0, 0), (0, 0)), [(0, 0)])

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


class SearchStateTests(unittest.TestCase):
    def test_changing_speed_does_not_jump(self):
        state = SearchState(10, 10000)
        state.run(lambda maze: (list(range(1000)), []), None, now=0)

        state.update(1000)
        self.assertEqual(state.animation_index, 100)

        state.change_speed(2, now=1000)
        state.update(1000)
        self.assertEqual(state.animation_index, 100)  # no jump

        state.update(1100)
        self.assertEqual(state.animation_index, 120)  # twice as fast

    def test_step_back_from_completed_stays_paused(self):
        state = SearchState(10, 10000)
        state.run(lambda maze: (list(range(1000)), []), None, now=0)
        state.update(20000)

        state.step(-1, now=20000)
        state.step(-1, now=20000)
        state.update(30000)

        self.assertEqual(state.animation_index, 998)
        self.assertTrue(state.paused)


if __name__ == "__main__":
    unittest.main()
