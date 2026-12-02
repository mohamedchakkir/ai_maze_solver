import pygame

from config import (
    EMPTY_COLOR,
    EXPLORED_COLOR,
    GOAL_COLOR,
    PATH_COLOR,
    START_COLOR,
    WALL_COLOR,
)


def draw_cells(
    screen,
    grid,
    start,
    goal,
    explored=None,
    path=None,
    cell_size=20,
    offset_x=0,
    offset_y=0,
):
    explored = explored or []
    path = path or []

    rows = len(grid)
    cols = len(grid[0])

    wall_tickness = 2

    screen.fill(EMPTY_COLOR)

    # Draw maze walls
    for row in range(rows):
        for col in range(cols):
            if grid[row][col] == 0:
                x = offset_x + col * cell_size
                y = offset_y + row * cell_size

                # Top wall
                if row == 0 or grid[row - 1][col] == 1:
                    pygame.draw.line(
                        screen, WALL_COLOR, (x, y), (x + cell_size, y), wall_tickness
                    )

                # Bottom wall
                if row == rows - 1 or grid[row + 1][col] == 1:
                    pygame.draw.line(
                        screen,
                        WALL_COLOR,
                        (x, y + cell_size),
                        (x + cell_size, y + cell_size),
                        wall_tickness,
                    )

                # Left wall
                if col == 0 or grid[row][col - 1] == 1:
                    pygame.draw.line(
                        screen,
                        WALL_COLOR,
                        (x, y),
                        (x, y + cell_size),
                        wall_tickness,
                    )

                # Right wall
                if col == cols - 1 or grid[row][col + 1] == 1:
                    pygame.draw.line(
                        screen,
                        WALL_COLOR,
                        (x + cell_size, y),
                        (x + cell_size, y + cell_size),
                        wall_tickness,
                    )

    # Draw explored cells
    for row, col in explored:
        if (row, col) != start and (row, col) != goal:
            rect = (
                offset_x + col * cell_size + 3,
                offset_y + row * cell_size + 3,
                cell_size - 6,
                cell_size - 6,
            )
            pygame.draw.rect(screen, EXPLORED_COLOR, rect)

    # Draw final path
    for row, col in path:
        if (row, col) != start and (row, col) != goal:
            rect = (
                offset_x + col * cell_size + 3,
                offset_y + row * cell_size + 3,
                cell_size - 6,
                cell_size - 6,
            )
            pygame.draw.rect(screen, PATH_COLOR, rect)

    # Draw start and goal
    draw_marker(screen, start, START_COLOR, cell_size, offset_x, offset_y)
    draw_marker(screen, goal, GOAL_COLOR, cell_size, offset_x, offset_y)


def draw_marker(screen, position, color, cell_size, offset_x, offset_y):
    row, col = position

    center_x = offset_x + col * cell_size + cell_size // 2
    center_y = offset_y + row * cell_size + cell_size // 2

    radius = cell_size // 3

    pygame.draw.circle(screen, color, (center_x, center_y), radius)


# ------------------


def load_fonts():
    return {
        "title": pygame.font.SysFont("consolas", 30, bold=True),
        "heading": pygame.font.SysFont("consolas", 18, bold=True),
        "normal": pygame.font.SysFont("consolas", 17),
        "small": pygame.font.SysFont("consolas", 15),
    }


def draw_text(screen, text, font, color, x, y):
    surface = font.render(str(text), True, color)
    screen.blit(surface, (x, y))


def draw_panel(
    screen,
    panel_x,
    screen_height,
    algorithm_names,
    selected_index,
    search,
    fonts,
):
    """Draw the side panel. `search` is the SearchState being shown."""
    panel_width = screen.get_width() - panel_x

    # Colors
    panel_bg = (12, 12, 12)
    border_color = (0, 255, 0)
    text_color = (230, 230, 230)
    muted_color = (150, 150, 150)
    blue = (40, 100, 255)
    yellow = (255, 220, 0)

    # # Fonts
    # title_font = pygame.font.SysFont("consolas", 30, bold=True)
    # heading_font = pygame.font.SysFont("consolas", 18, bold=True)
    # normal_font = pygame.font.SysFont("consolas", 17)
    # small_font = pygame.font.SysFont("consolas", 15)

    padding = 25
    x = panel_x + padding

    # Panel background
    pygame.draw.rect(
        screen,
        panel_bg,
        (panel_x, 0, panel_width, screen_height),
    )

    # Panel separator
    pygame.draw.line(
        screen,
        border_color,
        (panel_x, 0),
        (panel_x, screen_height),
        2,
    )

    # Header
    draw_text(screen, "AI MAZE", fonts["title"], border_color, x, 30)
    draw_text(screen, "SEARCH VISUALIZER", fonts["small"], muted_color, x, 65)

    # Algorithm section
    draw_text(screen, "ALGORITHM", fonts["heading"], muted_color, x, 105)

    algorithm_name = algorithm_names[selected_index].upper()

    pygame.draw.rect(
        screen,
        (20, 40, 20),
        (x, 130, panel_width - 2 * padding, 55),
        border_radius=8,
    )

    draw_text(screen, algorithm_name, fonts["title"], border_color, x + 15, 140)

    # Status section
    draw_text(screen, "STATUS", fonts["heading"], muted_color, x, 205)

    if search.paused:
        status = "Paused"
        status_color = yellow
    elif search.completed:
        status = "Completed"
        status_color = border_color
    elif search.searching:
        status = "Searching..."
        status_color = blue
    else:
        status = "Ready"
        status_color = text_color

    draw_text(screen, status, fonts["normal"], status_color, x, 235)

    # Statistics section
    draw_text(screen, "STATISTICS", fonts["heading"], muted_color, x, 275)

    draw_text(screen, "Explored", fonts["normal"], muted_color, x, 310)
    draw_text(screen, len(search.visible_explored), fonts["title"], blue, x, 335)

    draw_text(screen, "Path length (moves)", fonts["normal"], muted_color, x, 380)
    draw_text(screen, search.path_moves, fonts["title"], yellow, x, 405)

    # Algorithm time: label on the left, value right-aligned on the same line
    draw_text(screen, "Time", fonts["normal"], muted_color, x, 450)

    time_surface = fonts["normal"].render(
        f"{search.shown_time_ms:.3f} ms", True, text_color
    )
    time_rect = time_surface.get_rect()
    time_rect.topright = (panel_x + panel_width - padding, 450)
    screen.blit(time_surface, time_rect)

    # Controls section
    draw_text(screen, "CONTROLS", fonts["heading"], muted_color, x, 485)

    # Algorithm keys come from the registry: first name -> "1", second -> "2", ...
    algorithm_controls = [
        (name, str(number))
        for number, name in enumerate(algorithm_names, start=1)
    ]

    controls = [
        ("Run", "SPACE"),
        *algorithm_controls,
        ("Pause", "P"),
        ("Clear", "C"),
        ("New maze", "R"),
        ("Exit", "ESC"),
    ]

    control_y = 515

    for label, key in controls:
        draw_text(screen, label, fonts["small"], text_color, x, control_y)

        key_surface = fonts["small"].render(key, True, border_color)
        key_rect = key_surface.get_rect()

        key_rect.topright = (
            panel_x + panel_width - padding,
            control_y,
        )

        screen.blit(key_surface, key_rect)

        control_y += 30
