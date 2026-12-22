ROWS, COLS = 49, 69  # keep both odd so all four borders match

PANEL_WIDTH = 300
SCREEN_MARGIN = 30

# Colors
ACCENT_COLOR = (90, 200, 255)  # titles, key hints, panel divider

EMPTY_COLOR = (19, 22, 29)  # background and passages
WALL_COLOR = (54, 62, 80)
START_COLOR = (70, 220, 130)
GOAL_COLOR = (255, 86, 120)

EXPLORED_COLOR = (56, 150, 214)
PATH_COLOR = (255, 196, 54)
CARVING_COLOR = (255, 140, 0)  # cells on the generator's stack

# Panel colors
PANEL_BG_COLOR = (18, 21, 29)
PANEL_BOX_COLOR = (28, 32, 43)  # background of the selected-algorithm box
TEXT_COLOR = (230, 232, 238)
MUTED_TEXT_COLOR = (132, 140, 158)

ANIMATION_DELAY = 30  # slowest replay speed: ms per explored cell
# target ms for a whole replay (bigger mazes go faster)
REPLAY_DURATION = 10000

BRAID_RATIO = 0.5  # share of dead ends opened into loops
