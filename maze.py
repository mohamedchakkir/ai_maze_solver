# Grid cell values
PASSAGE = 0
WALL = 1

# Kinds of generation steps (recorded for the animation)
CARVE = "carve"
BACKTRACK = "backtrack"


class Maze:
    def __init__(self, rows, cols):
        self.rows = rows
        self.cols = cols

        self.start = (0, 0)
        self.goal = (rows - 1, cols - 1)

        self.grid = []
        self.generation_steps = []  # (kind, cells) in the order they happened

    def create_empty_grid(self):
        """A rows x cols grid filled with walls (each row is a separate list)."""
        return [[WALL] * self.cols for _ in range(self.rows)]

    def connect_endpoints(self):
        # Connect the start to the maze
        start_row, start_col = self.start
        self.grid[start_row][start_col] = PASSAGE
        self.grid[start_row][start_col + 1] = PASSAGE

        # Connect the goal to the maze
        goal_row, goal_col = self.goal
        self.grid[goal_row][goal_col] = PASSAGE
        self.grid[goal_row][goal_col - 1] = PASSAGE

    def generate(self, generator):
        generator(self)
        self.connect_endpoints()
