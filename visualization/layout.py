import pygame

from collections import namedtuple
from config import PANEL_WIDTH, SCREEN_MARGIN


Layout = namedtuple(
    "Layout", ["cell_size", "offset_x", "offset_y",
               "maze_area_width", "screen_height"]
)


def compute_layout(screen_width, screen_height, rows, cols):
    """Fit the maze (centered, with margins) into the area left of the panel."""
    maze_area_width = screen_width - PANEL_WIDTH
    available_width = maze_area_width - 2 * SCREEN_MARGIN
    available_height = screen_height - 2 * SCREEN_MARGIN

    cell_size = min(available_width // cols, available_height // rows)

    offset_x = (maze_area_width - cell_size * cols) // 2
    offset_y = (screen_height - cell_size * rows) // 2

    return Layout(cell_size, offset_x, offset_y, maze_area_width, screen_height)


def cell_rect(cell, layout, inset=0):
    """Screen rectangle of grid cell (row, col), optionally shrunk by `inset` px per side."""
    row, col = cell
    size = layout.cell_size
    return pygame.Rect(
        layout.offset_x + col * size + inset,
        layout.offset_y + row * size + inset,
        size - 2 * inset,
        size - 2 * inset,
    )
