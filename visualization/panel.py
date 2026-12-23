import pygame

from config import (
    ACCENT_COLOR,
    CARVING_COLOR,
    EXPLORED_COLOR,
    MUTED_TEXT_COLOR,
    PANEL_BG_COLOR,
    PANEL_BOX_COLOR,
    PATH_COLOR,
    START_COLOR,
    TEXT_COLOR,
)


PANEL_PADDING = 24
PANEL_TOP = 22
SECTION_GAP = 8  # space above and below a divider
HEADING_HEIGHT = 24
LINE_HEIGHT = 22  # one line of "normal" text
VALUE_HEIGHT = 36  # one big ("value" font) number
ROW_HEIGHT = 24  # one row of the table and of the controls
BUTTON_COLUMNS = 3
BUTTON_HEIGHT = 32
BUTTON_GAP = 6
BAR_HEIGHT = 8
TABLE_PATH_WIDTH = 80  # space the "path" column takes on the right
KEY_GAP = 10  # space between a control's key and its description
CONTROL_COLUMN_WIDTH = 130


def load_fonts():
    """Fonts used by the panel, keyed by role."""

    return {
        "title": pygame.font.SysFont("consolas", 28, bold=True),
        "value": pygame.font.SysFont("consolas", 30, bold=True),
        "heading": pygame.font.SysFont("consolas", 14, bold=True),
        "normal": pygame.font.SysFont("consolas", 16),
        "small": pygame.font.SysFont("consolas", 14),
    }


class PanelPen:
    """Writes panel rows top to bottom, keeping track of the current y position.

    Each method draws at the current y. Methods that take a `height` then move
    y down, so a section never needs absolute y coordinates.
    """

    def __init__(self, screen, fonts, left, right, top):
        self.screen = screen
        self.fonts = fonts
        self.left = left  # x where left-aligned text starts
        self.right = right  # x where right-aligned text ends
        self.y = top

    def write(self, text, font, color, x):
        """Write at x on the current line, without moving down."""
        self.screen.blit(self.fonts[font].render(
            str(text), True, color), (x, self.y))

    def write_right(self, text, font, color, right):
        """Write ending at `right` on the current line, without moving down."""
        surface = self.fonts[font].render(str(text), True, color)
        self.screen.blit(surface, surface.get_rect(topright=(right, self.y)))

    def text(self, text, font, color, height):
        """Write one line and move down by height."""
        self.write(text, font, color, self.left)
        self.y += height

    def heading(self, text, hint=""):
        """Section heading, with an optional key hint on the right."""
        self.write_right(hint, "small", MUTED_TEXT_COLOR, self.right)
        self.text(text, "heading", MUTED_TEXT_COLOR, HEADING_HEIGHT)

    def divider(self):
        """Horizontal line between two sections."""
        self.y += SECTION_GAP
        pygame.draw.line(self.screen, PANEL_BOX_COLOR,
                         (self.left, self.y), (self.right, self.y), 2)
        self.y += SECTION_GAP + 4

    def gap(self, height=SECTION_GAP):
        """Leave vertical space."""
        self.y += height


def draw_panel(
    screen, layout, algorithm_names, generator_name, selected_index, search,
    generation, results, fonts
):
    """Draw the side panel. `results` maps a solver name to (explored, path moves)."""
    panel_x = layout.maze_area_width
    panel_width = screen.get_width() - panel_x

    pygame.draw.rect(screen, PANEL_BG_COLOR,
                     (panel_x, 0, panel_width, screen.get_height()))

    pen = PanelPen(
        screen,
        fonts,
        left=panel_x + PANEL_PADDING,
        right=panel_x + panel_width - PANEL_PADDING,
        top=PANEL_TOP,
    )

    draw_header(pen)
    draw_solver_section(pen, algorithm_names, selected_index)
    draw_generator_section(pen, generator_name)
    draw_status_section(pen, search, generation)
    draw_statistics_section(pen, search)
    draw_results_section(pen, algorithm_names, selected_index, results)
    draw_controls_section(pen)


def draw_header(pen):
    pen.text("AI MAZE", "title", ACCENT_COLOR, 30)
    pen.divider()


def draw_solver_section(pen, algorithm_names, selected_index):
    pen.heading("SOLVER", f"keys 1-{len(algorithm_names)}")

    total_gap = BUTTON_GAP * (BUTTON_COLUMNS - 1)
    width = (pen.right - pen.left - total_gap) // BUTTON_COLUMNS

    for index, name in enumerate(algorithm_names):
        row, column = divmod(index, BUTTON_COLUMNS)
        button = pygame.Rect(
            pen.left + column * (width + BUTTON_GAP),
            pen.y + row * (BUTTON_HEIGHT + BUTTON_GAP),
            width,
            BUTTON_HEIGHT,
        )
        selected = index == selected_index
        fill = ACCENT_COLOR if selected else PANEL_BOX_COLOR
        color = PANEL_BG_COLOR if selected else TEXT_COLOR

        pygame.draw.rect(pen.screen, fill, button, border_radius=6)
        label = pen.fonts["small"].render(name, True, color)
        pen.screen.blit(label, label.get_rect(center=button.center))

    rows = (len(algorithm_names) + BUTTON_COLUMNS - 1) // BUTTON_COLUMNS
    pen.gap(rows * (BUTTON_HEIGHT + BUTTON_GAP) + SECTION_GAP)


def draw_generator_section(pen, generator_name):
    pen.heading("GENERATOR", "G")
    pen.text(generator_name, "normal", TEXT_COLOR, LINE_HEIGHT)
    pen.divider()


def get_status(search, generation):
    """Label, color and progress (0 to 1) of whatever is playing now."""
    if generation.animating:
        progress = generation.animation_index / len(generation.steps)
        return "Generating", CARVING_COLOR, progress
    if not search.searching:
        return "Ready", TEXT_COLOR, 0
    if search.completed:
        return "Completed", START_COLOR, 1

    progress = search.animation_index / len(search.explored)
    if search.paused:
        return "Paused", PATH_COLOR, progress
    return "Searching", ACCENT_COLOR, progress


def draw_status_section(pen, search, generation):
    status, color, progress = get_status(search, generation)

    pygame.draw.circle(pen.screen, color, (pen.left + 6, pen.y + 8), 5)
    pen.write(status, "normal", color, pen.left + 20)
    pen.write_right(f"{search.speed:g}x  {int(progress * 100)}%", "small",
                    MUTED_TEXT_COLOR, pen.right)
    pen.gap(LINE_HEIGHT)

    bar = pygame.Rect(pen.left, pen.y, pen.right - pen.left, BAR_HEIGHT)
    pygame.draw.rect(pen.screen, PANEL_BOX_COLOR, bar, border_radius=4)
    if progress > 0:
        bar.width = max(BAR_HEIGHT, int(bar.width * progress))
        pygame.draw.rect(pen.screen, color, bar, border_radius=4)
    pen.gap(BAR_HEIGHT + 12)


def draw_statistics_section(pen, search):
    middle = (pen.left + pen.right) // 2
    path = search.path_moves if search.completed else "-"

    pen.write("Explored", "small", MUTED_TEXT_COLOR, pen.left)
    pen.write("Path (moves)", "small", MUTED_TEXT_COLOR, middle)
    pen.gap(LINE_HEIGHT - 4)

    pen.write(len(search.visible_explored), "value", EXPLORED_COLOR, pen.left)
    pen.write(path, "value", PATH_COLOR, middle)
    pen.gap(VALUE_HEIGHT)

    pen.write("Time", "small", MUTED_TEXT_COLOR, pen.left)
    pen.write_right(f"{search.shown_time_ms:.3f} ms",
                    "small", TEXT_COLOR, pen.right)
    pen.gap(LINE_HEIGHT - 6)
    pen.divider()


def draw_results_section(pen, algorithm_names, selected_index, results):
    explored_right = pen.right - TABLE_PATH_WIDTH

    pen.heading("THIS MAZE")
    pen.write_right("explored", "small", MUTED_TEXT_COLOR, explored_right)
    pen.write_right("path", "small", MUTED_TEXT_COLOR, pen.right)
    pen.gap(LINE_HEIGHT)

    for index, name in enumerate(algorithm_names):
        if index == selected_index:
            highlight = (pen.left - 6, pen.y - 4,
                         pen.right - pen.left + 12, ROW_HEIGHT)
            pygame.draw.rect(pen.screen, PANEL_BOX_COLOR, highlight,
                             border_radius=4)

        explored, path = results.get(name, ("-", "-"))
        pen.write(name, "small", TEXT_COLOR, pen.left)
        pen.write_right(explored, "small", TEXT_COLOR, explored_right)
        pen.write_right(path, "small", TEXT_COLOR, pen.right)
        pen.gap(ROW_HEIGHT)

    pen.divider()


def draw_controls_section(pen):
    columns = [
        [("SPACE", "play"), ("+/-", "speed"), ("←/→", "step"), ("ESC", "exit")],
        [("C", "clear"), ("R", "new maze"), ("G", "generator")]
    ]
    top = pen.y
    left = pen.left

    for controls in columns:
        key_width = max(pen.fonts["small"].size(key)[0] for key, _ in controls)
        pen.y = top

        for key, label in controls:
            pen.write(key, "small", ACCENT_COLOR, left)
            pen.write(label, "small", MUTED_TEXT_COLOR,
                      left + key_width + KEY_GAP)
            pen.gap(ROW_HEIGHT)

        left += CONTROL_COLUMN_WIDTH
