import pygame

from maze import CARVE
from config import CARVING_COLOR, EMPTY_COLOR, WALL_COLOR
from .layout import cell_rect


class GenerationCache:
    """The maze being carved, kept between frames.

    Starts as one solid block of wall. Each frame only the newly revealed
    steps are painted: a carve paints its cells in CARVING_COLOR (on the
    stack), a backtrack paints them back to EMPTY_COLOR (finished).
    """

    def __init__(self):
        self.surface = None
        self.steps = None  # the steps list the cache was built from
        self.drawn = 0  # how many steps are already on the surface

    def update(self, maze, visible_count, layout):
        """Paint the generation steps revealed since the last frame."""

        steps = maze.generation_steps
        if steps is not self.steps or visible_count < self.drawn:
            self.surface = pygame.Surface(
                (layout.maze_area_width, layout.screen_height)
            )
            self.surface.fill(EMPTY_COLOR)
            maze_rect = (
                layout.offset_x,
                layout.offset_y,
                maze.cols * layout.cell_size,
                maze.rows * layout.cell_size,
            )
            pygame.draw.rect(self.surface, WALL_COLOR, maze_rect)
            self.steps = steps
            self.drawn = 0

        for kind, cells in steps[self.drawn: visible_count]:
            color = CARVING_COLOR if kind == CARVE else EMPTY_COLOR
            for cell in cells:
                pygame.draw.rect(self.surface, color, cell_rect(cell, layout))
        self.drawn = visible_count


def draw_generation(screen, generation_cache, maze, visible_count, layout):
    """Draw the maze as it is being carved."""
    generation_cache.update(maze, visible_count, layout)
    screen.blit(generation_cache.surface, (0, 0))
