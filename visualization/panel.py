import math

import pygame

from config import (
    ACCENT_COLOR,
    CARVING_COLOR,
    EXPLORED_COLOR,
    MUTED_TEXT_COLOR,
    PANEL_BG_COLOR,
    PANEL_BOX_COLOR,
    PATH_COLOR,
    TEXT_COLOR,
)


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
    """Fonts used by the panel, keyed by role."""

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
        """Write one line and move down by height."""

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
        """Write a section heading."""

        self.text(text, "heading", MUTED_TEXT_COLOR, HEADING_HEIGHT)

    def gap(self, height=SECTION_GAP):
        """Leave vertical space."""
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
        ("Play", "SPACE"),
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
