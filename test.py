"""Tests for maze generation, the search algorithms, and SearchState.

Run with:  python -m unittest test        (no extra packages needed)
"""

import random
import unittest

from algorithms import ALGORITHMS, bfs, get_neighbors, reconstruct_path
from maze import PASSAGE, WALL, Maze
from search_state import SearchState

SEEDS = range(20)


def maze_from_rows(*rows):
    """Build a Maze from strings: '#' = wall, '.' = passage. Start/goal = corners."""
    maze = Maze(len(rows), len(rows[0]))
    maze.grid = [[WALL if ch == "#" else PASSAGE for ch in row] for row in rows]
    return maze


def generated_maze(seed, size=21):
    random.seed(seed)
    maze = Maze(size, size)
    maze.generate()
    return maze


class MazeTests(unittest.TestCase):
    def test_grid_has_requested_size(self):
        maze = generated_maze(0, size=11)
        self.assertEqual(len(maze.grid), 11)
        self.assertTrue(all(len(row) == 11 for row in maze.grid))

    def test_empty_grid_rows_are_independent(self):
        # Guards against [[WALL] * cols] * rows, where every row is the same list
        grid = Maze(3, 3).create_empty_grid()
        grid[0][0] = PASSAGE
        self.assertEqual(grid[1][0], WALL)

    def test_start_and_goal_are_open(self):
        for seed in SEEDS:
            maze = generated_maze(seed)
            self.assertEqual(maze.grid[0][0], PASSAGE)
            self.assertEqual(maze.grid[-1][-1], PASSAGE)


class AlgorithmTests(unittest.TestCase):
    def assert_valid_path(self, maze, path):
        self.assertEqual(path[0], maze.start)
        self.assertEqual(path[-1], maze.goal)
        self.assertEqual(len(path), len(set(path)), "path visits a cell twice")
        for row, col in path:
            self.assertEqual(maze.grid[row][col], PASSAGE, f"path goes through wall {(row, col)}")
        for (r1, c1), (r2, c2) in zip(path, path[1:]):
            self.assertEqual(abs(r1 - r2) + abs(c1 - c2), 1, "path jumps between cells")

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
        self.assertEqual(sorted(get_neighbors(maze, (1, 1))), [(1, 0), (1, 2), (2, 1)])

    def test_reconstruct_path(self):
        parent = {(0, 1): (0, 0), (0, 2): (0, 1)}
        self.assertEqual(reconstruct_path(parent, (0, 0), (0, 2)), [(0, 0), (0, 1), (0, 2)])
        self.assertEqual(reconstruct_path(parent, (0, 0), (5, 5)), [])
        self.assertEqual(reconstruct_path({}, (0, 0), (0, 0)), [(0, 0)])


def fake_algorithm(maze):
    """Stand-in search: 3 explored cells and a 2-cell path."""
    return [(0, 0), (0, 1), (1, 1)], [(0, 0), (0, 1)]


class SearchStateTests(unittest.TestCase):
    def setUp(self):
        self.state = SearchState(animation_delay=10)

    def test_starts_ready(self):
        self.assertFalse(self.state.searching)
        self.assertFalse(self.state.completed)
        self.assertEqual(self.state.visible_explored, [])
        self.assertEqual(self.state.path_moves, 0)

    def test_replay_reveals_one_cell_per_delay(self):
        self.state.run(fake_algorithm, None, now=0)
        self.assertTrue(self.state.animating)

        self.state.update(now=5)  # not enough time yet
        self.assertEqual(len(self.state.visible_explored), 0)

        self.state.update(now=10)
        self.assertEqual(len(self.state.visible_explored), 1)

        self.state.update(now=20)
        self.state.update(now=30)
        self.assertTrue(self.state.completed)
        self.assertEqual(len(self.state.visible_explored), 3)

    def test_path_and_time_only_shown_when_completed(self):
        self.state.run(fake_algorithm, None, now=0)
        self.assertEqual(self.state.visible_path, [])
        self.assertEqual(self.state.path_moves, 0)
        self.assertEqual(self.state.shown_time_ms, 0)

        for now in (10, 20, 30):
            self.state.update(now)

        self.assertEqual(self.state.visible_path, [(0, 0), (0, 1)])
        self.assertEqual(self.state.path_moves, 1)
        self.assertEqual(self.state.shown_time_ms, self.state.execution_time_ms)

    def test_pause_stops_the_replay(self):
        self.state.run(fake_algorithm, None, now=0)
        self.state.toggle_pause()
        self.state.update(now=100)
        self.assertEqual(len(self.state.visible_explored), 0)

        self.state.toggle_pause()
        self.state.update(now=110)
        self.assertEqual(len(self.state.visible_explored), 1)

    def test_pause_ignored_after_completion(self):
        self.state.run(fake_algorithm, None, now=0)
        for now in (10, 20, 30):
            self.state.update(now)
        self.state.toggle_pause()
        self.assertFalse(self.state.paused)

    def test_clear_resets_everything(self):
        self.state.run(fake_algorithm, None, now=0)
        self.state.update(now=10)
        self.state.clear()
        self.assertFalse(self.state.searching)
        self.assertEqual(self.state.explored, [])
        self.assertEqual(self.state.path, [])
        self.assertEqual(self.state.execution_time_ms, 0)


if __name__ == "__main__":
    unittest.main()
