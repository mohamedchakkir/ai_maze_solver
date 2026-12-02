from collections import namedtuple

import pygame

from algorithms import ALGORITHMS
from config import ANIMATION_DELAY, COLS, PANEL_WIDTH, ROWS, SCREEN_MARGIN
from maze import Maze
from search_state import SearchState
from visualization import draw_cells, draw_panel, load_fonts

SCREEN_SIZE = (1280, 720)
FPS = 60

Layout = namedtuple("Layout", ["cell_size", "offset_x", "offset_y", "maze_area_width"])


def compute_layout(screen_width, screen_height):
    """Fit the maze (centered, with margins) into the area left of the panel."""
    maze_area_width = screen_width - PANEL_WIDTH
    available_width = maze_area_width - 2 * SCREEN_MARGIN
    available_height = screen_height - 2 * SCREEN_MARGIN

    cell_size = min(available_width // COLS, available_height // ROWS)

    offset_x = (maze_area_width - cell_size * COLS) // 2
    offset_y = (screen_height - cell_size * ROWS) // 2

    return Layout(cell_size, offset_x, offset_y, maze_area_width)


def new_maze():
    maze = Maze(ROWS, COLS)
    maze.generate()
    return maze


def main():
    pygame.init()
    fonts = load_fonts()

    screen = pygame.display.set_mode(SCREEN_SIZE)
    pygame.display.set_caption("AI Maze Search Visualizer")
    screen_width, screen_height = screen.get_size()
    layout = compute_layout(screen_width, screen_height)

    clock = pygame.time.Clock()

    maze = new_maze()
    search = SearchState(ANIMATION_DELAY)

    selected_index = 0  # position in ALGORITHMS; key 1 selects index 0
    algorithm_names = [name for name, _ in ALGORITHMS]

    running = True
    while running:
        # --- Input ---
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False

                elif event.key == pygame.K_SPACE and not search.searching:
                    _, algorithm = ALGORITHMS[selected_index]
                    search.run(algorithm, maze, pygame.time.get_ticks())

                elif event.key == pygame.K_p:
                    search.toggle_pause()

                elif event.key == pygame.K_c:
                    search.clear()

                elif event.key == pygame.K_r:
                    maze = new_maze()
                    search.clear()

                # Number keys 1..N select the matching entry in ALGORITHMS
                elif pygame.K_1 <= event.key < pygame.K_1 + len(ALGORITHMS):
                    selected_index = event.key - pygame.K_1
                    search.clear()

        # --- Update ---
        search.update(pygame.time.get_ticks())

        # --- Draw ---
        draw_cells(
            screen,
            maze.grid,
            maze.start,
            maze.goal,
            search.visible_explored,
            search.visible_path,
            layout.cell_size,
            layout.offset_x,
            layout.offset_y,
        )

        draw_panel(
            screen,
            layout.maze_area_width,
            screen_height,
            algorithm_names,
            selected_index,
            search,
            fonts,
        )

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()


if __name__ == "__main__":
    main()
