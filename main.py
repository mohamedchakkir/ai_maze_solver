import pygame
from solvers import ALGORITHMS
from generators import GENERATORS
from config import ANIMATION_DELAY, COLS, EMPTY_COLOR, REPLAY_DURATION, ROWS
from maze import Maze
from generation_state import GenerationState
from search_state import SearchState
from visualization import (
    ExploredCache,
    GenerationCache,
    compute_layout,
    draw_board,
    draw_generation,
    draw_panel,
    load_fonts,
    render_walls,
)

SCREEN_SIZE = (1280, 720)
FPS = 60


def new_maze():
    maze = Maze(ROWS, COLS)
    maze.generate(GENERATORS[0][1])  # Use the first generator in the list
    return maze


def main():
    pygame.init()
    fonts = load_fonts()

    screen = pygame.display.set_mode(SCREEN_SIZE)
    pygame.display.set_caption("AI Maze Search Visualizer")
    screen_width, screen_height = screen.get_size()
    layout = compute_layout(screen_width, screen_height, ROWS, COLS)

    clock = pygame.time.Clock()

    maze = new_maze()
    # walls never change during a search
    walls = render_walls(maze.grid, layout)
    explored_cache = ExploredCache()  # resets itself on clear / new maze
    search = SearchState(ANIMATION_DELAY, REPLAY_DURATION)

    generation = GenerationState(ANIMATION_DELAY, REPLAY_DURATION)
    generation_cache = GenerationCache()
    generation.start(maze.generation_steps, pygame.time.get_ticks())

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

                elif event.key == pygame.K_SPACE and not search.searching and not generation.animating:
                    _, algorithm = ALGORITHMS[selected_index]
                    search.run(algorithm, maze, pygame.time.get_ticks())

                elif event.key == pygame.K_p:
                    search.toggle_pause(pygame.time.get_ticks())

                elif event.key == pygame.K_c:
                    search.clear()

                elif event.key == pygame.K_r:
                    maze = new_maze()
                    walls = render_walls(maze.grid, layout)
                    search.clear()
                    generation.start(maze.generation_steps,
                                     pygame.time.get_ticks())

                # Number keys 1..N select the matching entry in ALGORITHMS
                elif pygame.K_1 <= event.key < pygame.K_1 + len(ALGORITHMS):
                    selected_index = event.key - pygame.K_1
                    search.clear()

        # --- Update ---
        search.update(pygame.time.get_ticks())
        generation.update(pygame.time.get_ticks())

        # --- Draw ---
        screen.fill(EMPTY_COLOR)  # clear last frame
        if generation.animating:
            draw_generation(
                screen, generation_cache, maze, generation.animation_index, layout
            )
        else:
            draw_board(
                screen,
                maze,
                walls,
                explored_cache,
                search.visible_explored,
                search.visible_path,
                layout,
            )
        draw_panel(
            screen,
            layout,
            algorithm_names,
            selected_index,
            search,
            fonts,
            generation.animating,
        )

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()


if __name__ == "__main__":
    main()
