ROWS, COLS = 201, 301

PANEL_WIDTH = 300
SCREEN_MARGIN = 30

# Colors
ACCENT_COLOR = (0, 255, 0)  # the green used for walls, titles and key hints

EMPTY_COLOR = (0, 0, 0)
WALL_COLOR = ACCENT_COLOR
START_COLOR = (255, 60, 60)
GOAL_COLOR = (230, 50, 230)

EXPLORED_COLOR = (40, 100, 255)
PATH_COLOR = (255, 220, 0)
CARVING_COLOR = (255, 140, 0)  # cells on the generator's stack

# Panel colors
PANEL_BG_COLOR = (12, 12, 12)
PANEL_BOX_COLOR = (20, 40, 20)  # background of the selected-algorithm box
TEXT_COLOR = (230, 230, 230)
MUTED_TEXT_COLOR = (150, 150, 150)

ANIMATION_DELAY = 30  # slowest replay speed: ms per explored cell
REPLAY_DURATION = 10000  # target ms for a whole replay (bigger mazes go faster)
