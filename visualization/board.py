import pygame

from maze import PASSAGE, WALL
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
        if walls is not self.walls or len(explored) < self.drawn:
            self.surface = walls.copy()
            self.walls = walls
            self.drawn = 0

        new_cells = explored[self.drawn:]
        draw_cell_fills(self.surface, new_cells,
                        EXPLORED_COLOR, layout, skip=skip)
        self.drawn = len(explored)


def draw_board(screen, maze, walls, explored_cache, explored, path, layout):
    """Draw the cached walls and explored cells, then the path and markers."""
    endpoints = {maze.start, maze.goal}  # keep the markers visible on top

    explored_cache.update(walls, explored, layout, skip=endpoints)
    screen.blit(explored_cache.surface, (0, 0))

    draw_cell_fills(screen, path, PATH_COLOR, layout, skip=endpoints)

    draw_marker(screen, maze.start, START_COLOR, layout)
    draw_marker(screen, maze.goal, GOAL_COLOR, layout)


def draw_walls(screen, grid, layout):
    """For every passage cell, draw a line on each side that borders a wall or the edge."""
    rows = len(grid)
    cols = len(grid[0])

    wall_tickness = max(1, layout.cell_size // 12)

    for row in range(rows):
        for col in range(cols):
            if grid[row][col] != PASSAGE:
                continue

            rect = cell_rect((row, col), layout)

            sides = [
                (row == 0 or grid[row - 1][col] ==
                 WALL, rect.topleft, rect.topright),
                (
                    row == rows - 1 or grid[row + 1][col] == WALL,
                    rect.bottomleft,
                    rect.bottomright,
                ),
                (col == 0 or grid[row][col - 1] ==
                 WALL, rect.topleft, rect.bottomleft),
                (
                    col == cols - 1 or grid[row][col + 1] == WALL,
                    rect.topright,
                    rect.bottomright,
                ),
            ]

            for is_wall, line_start, line_end in sides:
                if is_wall:
                    pygame.draw.line(
                        screen, WALL_COLOR, line_start, line_end, wall_tickness
                    )


def draw_cell_fills(screen, cells, color, layout, skip=()):
    """Fill each cell in `cells` with a slightly inset square, except those in `skip`."""

    inset = min(3, (layout.cell_size - 1) // 4)

    for cell in cells:
        if cell not in skip:
            pygame.draw.rect(screen, color, cell_rect(cell, layout, inset))


def draw_marker(screen, cell, color, layout):
    """Draw a circle in the center of `cell`."""
    rect = cell_rect(cell, layout)
    radius = max(1, layout.cell_size // 3)

    pygame.draw.circle(screen, color, rect.center, radius)
