import time

import pygame

from algorithms import ALGORITHMS
from config import ANIMATION_DELAY, COLS, PANEL_WIDTH, ROWS, SCREEN_MARGIN
from maze import Maze
from visualization import draw_cells, draw_panel, load_fonts

pygame.init()
fonts = load_fonts()

screen = pygame.display.set_mode((1280, 720))
SCREEN_WIDTH, SCREEN_HEIGHT = screen.get_size()
pygame.display.set_caption("AI Maze Search Visualizer")


clock = pygame.time.Clock()
running = True

maze = Maze(ROWS, COLS)
maze.generate()

# Layout calculations
maze_area_width = SCREEN_WIDTH - PANEL_WIDTH
available_width = maze_area_width - 2 * SCREEN_MARGIN
available_height = SCREEN_HEIGHT - 2 * SCREEN_MARGIN

CELL_SIZE = min(available_width // COLS, available_height // ROWS)

maze_width = CELL_SIZE * COLS
maze_height = CELL_SIZE * ROWS

maze_offset_x = (maze_area_width - maze_width) // 2
maze_offset_y = (SCREEN_HEIGHT - maze_height) // 2

selected_index = 0  # position in ALGORITHMS; key 1 selects index 0
algorithm_names = [name for name, _ in ALGORITHMS]

explored = []
path = []
searching = False
animation_index = 0
last_animation_time = 0
paused = False
execution_time_ms = 0


def clear_search():
    global explored, path, animation_index, searching, paused, execution_time_ms

    explored = []
    path = []
    animation_index = 0
    searching = False
    paused = False
    execution_time_ms = 0


while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE and not searching:
                start_time = time.perf_counter()
                _, algorithm = ALGORITHMS[selected_index]
                explored, path = algorithm(maze)
                execution_time = time.perf_counter() - start_time
                animation_index = 0
                searching = True
                paused = False
                last_animation_time = pygame.time.get_ticks()
                execution_time_ms = execution_time * 1000

            if (
                event.key == pygame.K_p
                and searching
                and animation_index < len(explored)
            ):
                paused = not paused

            if event.key == pygame.K_c:
                clear_search()

            if event.key == pygame.K_r:
                maze = Maze(ROWS, COLS)
                maze.generate()
                clear_search()

            # Number keys 1..N select the matching entry in ALGORITHMS
            if pygame.K_1 <= event.key < pygame.K_1 + len(ALGORITHMS):
                selected_index = event.key - pygame.K_1
                clear_search()

            if event.key == pygame.K_ESCAPE:
                running = False

    if searching and animation_index < len(explored):
        current_time = pygame.time.get_ticks()

        if not paused and current_time - last_animation_time >= ANIMATION_DELAY:
            animation_index += 1
            last_animation_time = current_time

    visible_explored = explored[:animation_index]
    visible_path = path if animation_index >= len(explored) else []

    draw_cells(
        screen,
        maze.grid,
        maze.start,
        maze.goal,
        visible_explored,
        visible_path,
        CELL_SIZE,
        maze_offset_x,
        maze_offset_y,
    )

    completed = searching and animation_index >= len(explored)

    draw_panel(
        screen,
        maze_area_width,
        SCREEN_HEIGHT,
        algorithm_names,
        selected_index,
        len(visible_explored),
        len(path) - 1 if visible_path else 0,
        searching,
        paused,
        completed,
        execution_time_ms if completed else 0,
        fonts,
    )

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
