import math
from collections import namedtuple

import pygame

from config import (
    ACCENT_COLOR,
    CARVING_COLOR,
    EMPTY_COLOR,
    EXPLORED_COLOR,
    GOAL_COLOR,
    MUTED_TEXT_COLOR,
    PANEL_BG_COLOR,
    PANEL_BOX_COLOR,
    PANEL_WIDTH,
    PATH_COLOR,
    SCREEN_MARGIN,
    START_COLOR,
    TEXT_COLOR,
    WALL_COLOR,
)
from maze import CARVE, PASSAGE, WALL

# =====================================================================
# Layout
# =====================================================================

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


# =====================================================================
# Maze board
# =====================================================================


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


# =====================================================================
# Side panel
# =====================================================================

PANEL_PADDING = 25
PANEL_TOP = 30
SECTION_GAP = 15  # space after a section, before the next heading
HEADING_HEIGHT = 30
LINE_HEIGHT = 25  # one line of "normal" text
VALUE_HEIGHT = 45  # one big ("title" font) number
CONTROL_ROW_HEIGHT = 30
CONTROL_COLUMNS = 2
CONTROL_COLUMN_GAP = 20  # space between the two control columns
ALGORITHM_BOX_HEIGHT = 55


def load_fonts():
    return {
        "title": pygame.font.SysFont("consolas", 30, bold=True),
        "heading": pygame.font.SysFont("consolas", 18, bold=True),
        "normal": pygame.font.SysFont("consolas", 17),
        "small": pygame.font.SysFont("consolas", 15),
    }


class PanelPen:
    """Writes panel rows top to bottom, keeping track of the current y position.

    Each method draws at the current y and then moves y down, so a section
    only says *what* to draw and how tall it is, never absolute coordinates.
    """

    def __init__(self, screen, fonts, left, right, top):
        self.screen = screen
        self.fonts = fonts
        self.left = left  # x where left-aligned text starts
        self.right = right  # x where right-aligned text ends
        self.y = top

    def text(self, text, font, color, height, indent=0):
        surface = self.fonts[font].render(str(text), True, color)
        self.screen.blit(surface, (self.left + indent, self.y))
        self.y += height

    def label_value(self, label, value, font, label_color, value_color, height):
        """Label on the left, value right-aligned on the same line."""
        label_surface = self.fonts[font].render(str(label), True, label_color)
        self.screen.blit(label_surface, (self.left, self.y))

        value_surface = self.fonts[font].render(str(value), True, value_color)
        value_rect = value_surface.get_rect(topright=(self.right, self.y))
        self.screen.blit(value_surface, value_rect)

        self.y += height

    def heading(self, text):
        self.text(text, "heading", MUTED_TEXT_COLOR, HEADING_HEIGHT)

    def gap(self, height=SECTION_GAP):
        self.y += height


def draw_panel(
    screen, layout, algorithm_names, generator_name, selected_index, search, fonts, generating
):
    """Draw the side panel. `search` is the SearchState being shown."""
    panel_x = layout.maze_area_width
    panel_width = screen.get_width() - panel_x
    screen_height = screen.get_height()

    # Background and separator line
    pygame.draw.rect(screen, PANEL_BG_COLOR,
                     (panel_x, 0, panel_width, screen_height))
    pygame.draw.line(screen, ACCENT_COLOR, (panel_x, 0),
                     (panel_x, screen_height), 2)

    pen = PanelPen(
        screen,
        fonts,
        left=panel_x + PANEL_PADDING,
        right=panel_x + panel_width - PANEL_PADDING,
        top=PANEL_TOP,
    )

    draw_header(pen)
    draw_algorithm_section(pen, algorithm_names[selected_index])
    draw_generator_section(pen, generator_name)
    draw_status_section(pen, search, generating)
    draw_statistics_section(pen, search)
    draw_controls_section(pen, algorithm_names)


def draw_header(pen):
    pen.text("AI MAZE", "title", ACCENT_COLOR, 35)
    pen.text("SEARCH VISUALIZER", "small", MUTED_TEXT_COLOR, LINE_HEIGHT)
    pen.gap()


def draw_algorithm_section(pen, algorithm_name):
    pen.heading("ALGORITHM")

    box = (pen.left, pen.y, pen.right - pen.left, ALGORITHM_BOX_HEIGHT)
    pygame.draw.rect(pen.screen, PANEL_BOX_COLOR, box, border_radius=8)

    # Name sits inside the box, 10px from its top; together they span the box height
    pen.gap(10)
    pen.text(
        algorithm_name.upper(),
        "title",
        ACCENT_COLOR,
        ALGORITHM_BOX_HEIGHT - 10,
        indent=15,
    )
    pen.gap()


def draw_generator_section(pen, generator_name):
    pen.heading("GENERATOR")
    pen.text(generator_name, "normal", TEXT_COLOR, LINE_HEIGHT)
    pen.gap()


def search_status(search, generating):
    """Status label and its color for the current search state."""
    if generating:
        return "Generating...", CARVING_COLOR
    if search.paused:
        return "Paused", PATH_COLOR
    if search.completed:
        return "Completed", ACCENT_COLOR
    if search.searching:
        return "Searching...", EXPLORED_COLOR
    return "Ready", TEXT_COLOR


def draw_status_section(pen, search, generating):
    pen.heading("STATUS")

    status, color = search_status(search, generating)
    pen.text(status, "normal", color, LINE_HEIGHT)
    pen.gap()


def draw_statistics_section(pen, search):
    pen.heading("STATISTICS")

    pen.text("Explored", "normal", MUTED_TEXT_COLOR, LINE_HEIGHT)
    pen.text(len(search.visible_explored),
             "title", EXPLORED_COLOR, VALUE_HEIGHT)

    pen.text("Path length (moves)", "normal", MUTED_TEXT_COLOR, LINE_HEIGHT)
    pen.text(search.path_moves, "title", PATH_COLOR, VALUE_HEIGHT)

    pen.label_value(
        "Time",
        f"{search.shown_time_ms:.3f} ms",
        "normal",
        MUTED_TEXT_COLOR,
        TEXT_COLOR,
        LINE_HEIGHT,
    )
    pen.gap()


def draw_controls_section(pen, algorithm_names):
    pen.heading("CONTROLS")

    # Algorithm keys come from the registry: first name -> "1", second -> "2", ...
    algorithm_controls = [
        (name, str(number)) for number, name in enumerate(algorithm_names, start=1)
    ]

    controls = [
        *algorithm_controls,
        ("Run", "SPACE"),
        ("Pause", "P"),
        ("Clear", "C"),
        ("Generator", "G"),
        ("New maze", "R"),
        ("Exit", "ESC"),
    ]

    # Two columns, filled top to bottom: the left column fills up first
    rows = math.ceil(len(controls) / CONTROL_COLUMNS)
    column_width = (pen.right - pen.left -
                    CONTROL_COLUMN_GAP) // CONTROL_COLUMNS
    top = pen.y

    for index, (label, key) in enumerate(controls):
        column, row = divmod(index, rows)
        left = pen.left + column * (column_width + CONTROL_COLUMN_GAP)

        # A small pen per cell, so label_value aligns within the column
        cell_pen = PanelPen(
            pen.screen,
            pen.fonts,
            left=left,
            right=left + column_width,
            top=top + row * CONTROL_ROW_HEIGHT,
        )
        cell_pen.label_value(
            label, key, "small", TEXT_COLOR, ACCENT_COLOR, CONTROL_ROW_HEIGHT
        )

    pen.y = top + rows * CONTROL_ROW_HEIGHT
