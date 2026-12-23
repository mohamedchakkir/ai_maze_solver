import pygame
from solvers import ALGORITHMS
from generators import GENERATORS
from config import ANIMATION_DELAY, COLS, EMPTY_COLOR, REPLAY_DURATION, ROWS, BRAID_RATIO
from generators.braid import braid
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


def new_maze(generator_index):
    """Build a maze with the generator at generator_index."""

    maze = Maze(ROWS, COLS)
    maze.generate(GENERATORS[generator_index][1])  # Use the selected generator
    braid(maze, BRAID_RATIO)
    return maze


def main():
    """Run the window: handle input, update the replays and draw each frame."""

    pygame.init()
    fonts = load_fonts()

    screen = pygame.display.set_mode(SCREEN_SIZE)
    pygame.display.set_caption("AI Maze Search Visualizer")
    screen_width, screen_height = screen.get_size()
    layout = compute_layout(screen_width, screen_height, ROWS, COLS)

    clock = pygame.time.Clock()

    generator_index = 0  # position in GENERATORS;
    generator_names = [name for name, _ in GENERATORS]

    maze = new_maze(generator_index)  # initial maze
    # walls never change during a search
    walls = render_walls(maze.grid, layout)
    explored_cache = ExploredCache()  # resets itself on clear / new maze
    search = SearchState(ANIMATION_DELAY, REPLAY_DURATION)

    generation = GenerationState(ANIMATION_DELAY, REPLAY_DURATION)
    generation_cache = GenerationCache()
    generation.start(maze.generation_steps, pygame.time.get_ticks())

    selected_index = 0  # position in ALGORITHMS; key 1 selects index 0
    algorithm_names = [name for name, _ in ALGORITHMS]
    results = {}

    running = True
    while running:
        # --- Input ---
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False

                elif event.key == pygame.K_SPACE and not generation.animating:
                    if search.animating:
                        search.toggle_pause(pygame.time.get_ticks())
                    else:
                        _, algorithm = ALGORITHMS[selected_index]
                        search.run(algorithm, maze, pygame.time.get_ticks())

                elif event.key == pygame.K_c:
                    search.clear()

                elif event.key in (pygame.K_MINUS, pygame.K_KP_MINUS):
                    search.change_speed(0.5, pygame.time.get_ticks())

                elif event.key in (pygame.K_PLUS, pygame.K_EQUALS, pygame.K_KP_PLUS):
                    search.change_speed(2.0, pygame.time.get_ticks())

                elif event.key == pygame.K_LEFT:
                    search.step(-1, pygame.time.get_ticks())

                elif event.key == pygame.K_RIGHT:
                    search.step(1, pygame.time.get_ticks())

                # Number keys 1..N select the matching entry in ALGORITHMS
                elif pygame.K_1 <= event.key < pygame.K_1 + len(ALGORITHMS):
                    selected_index = event.key - pygame.K_1
                    search.clear()

                elif event.key in (pygame.K_r, pygame.K_g):
                    if event.key == pygame.K_g:
                        generator_index = (
                            generator_index + 1) % len(GENERATORS)
                    maze = new_maze(generator_index)
                    walls = render_walls(maze.grid, layout)
                    search.clear()
                    results.clear()
                    generation.start(maze.generation_steps,
                                     pygame.time.get_ticks())

        # --- Update ---
        search.update(pygame.time.get_ticks())
        generation.update(pygame.time.get_ticks())
        if search.completed:
            name = algorithm_names[selected_index]
            results[name] = (len(search.explored), search.path_moves)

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
            generator_names[generator_index],
            selected_index,
            search,
            generation,
            results,
            fonts,
        )

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()


if __name__ == "__main__":
    main()
