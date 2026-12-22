import pygame

from maze import WALL
from config import EMPTY_COLOR, EXPLORED_COLOR, PATH_COLOR, START_COLOR, GOAL_COLOR, WALL_COLOR
from .layout import cell_rect


def render_walls(grid, layout):
    """Draw the walls once onto their own surface, covering the maze area.

    Walls only change with a new maze, so the main loop keeps this surface
    and blits it each frame instead of redrawing every wall line.
    """
    surface = pygame.Surface((layout.maze_area_width, layout.screen_height))
    surface.fill(EMPTY_COLOR)
    draw_walls(surface, grid, layout)
    return surface


class ExploredCache:
    """Walls plus the explored cells drawn so far, kept between frames.

    Each frame only the newly revealed cells are drawn. When the visible count
    drops (clear, new run, new maze) or the walls surface changes, the cache
    starts over from a fresh copy of the walls.
    """

    def __init__(self):
        self.surface = None
        self.walls = None  # the walls surface the cache was built from
        self.drawn = 0  # how many explored cells are already on the surface

    def update(self, walls, explored, layout, skip):
        """Paint the newly explored cells, starting over if the walls or run changed."""

        if walls is not self.walls or len(explored) < self.drawn:
            self.surface = walls.copy()
            self.walls = walls
            self.drawn = 0

        new_cells = explored[self.drawn:]
        draw_cell_fills(self.surface, new_cells,
                        EXPLORED_COLOR, layout, skip=skip)
        self.drawn = len(explored)


def draw_board(surface, maze, walls, explored_cache, explored, path, layout):
    """Draw the cached walls and explored cells, then the path and markers."""

    endpoints = {maze.start, maze.goal}  # keep the markers visible on top

    explored_cache.update(walls, explored, layout, skip=endpoints)
    surface.blit(explored_cache.surface, (0, 0))

    draw_cell_fills(surface, path, PATH_COLOR, layout,
                    skip=endpoints)

    draw_marker(surface, maze.start, START_COLOR, layout)
    draw_marker(surface, maze.goal, GOAL_COLOR, layout)


def draw_walls(surface, grid, layout):
    """Fill every wall cell of `grid` with solid square"""

    for row, cells in enumerate(grid):
        for col, value in enumerate(cells):
            if value == WALL:
                pygame.draw.rect(surface, WALL_COLOR,
                                 cell_rect((row, col), layout))


def draw_cell_fills(surface, cells, color, layout, skip=()):
    """Fill each cell in `cells` except those in `skip`, shrunk by `inset` pixels"""

    for cell in cells:
        if cell not in skip:
            pygame.draw.rect(surface, color, cell_rect(cell, layout))


def draw_marker(surface, cell, color, layout):
    """Draw a circle in the center of `cell`."""

    rect = cell_rect(cell, layout)
    radius = max(4, layout.cell_size * 2 // 3)

    pygame.draw.circle(surface, color, rect.center, radius)
