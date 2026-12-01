import random


class Maze:
    def __init__(self, rows, cols):
        self.rows = rows
        self.cols = cols

        self.start = (0, 0)
        self.goal = (rows - 1, cols - 1)

        self.grid = []

    def create_empty_grid(self):
        grid = []

        for row in range(self.rows):
            current_row = []

            for col in range(self.cols):
                current_row.append(1)

            grid.append(current_row)
        return grid

    def get_unvisited_neighbors(self, current, visited):

        neighbors = []
        row, col = current

        directions = [
            (-2, 0),  # Up
            (2, 0),  # Down
            (0, -2),  # Left
            (0, 2),  # Right
        ]

        for dr, dc in directions:
            new_row = dr + row
            new_col = dc + col

            # Check if the neighbor is within bounds and not visited
            if (
                0 < new_row < self.rows
                and 0 < new_col < self.cols
                and (new_row, new_col) not in visited
            ):
                neighbors.append((new_row, new_col))

        return neighbors

    def generate_recursive_backtracker(self):
        # 1. Create the grid filled with walls
        self.grid = self.create_empty_grid()

        # 2. Choose the starting cell
        start = (1, 1)

        # 3. Create an empty visited set
        visited = set()

        # 4. Create a stack containing the starting cell
        stack = [start]

        # 5. Mark the starting cell as visited and as a passage
        visited.add(start)
        self.grid[start[0]][start[1]] = 0

        while stack:
            current = stack[-1]

            neighbors = self.get_unvisited_neighbors(current, visited)

            if neighbors:
                neighbor = random.choice(neighbors)

                # Calculate the wall between current and neighbor
                wall_row = (current[0] + neighbor[0]) // 2
                wall_col = (current[1] + neighbor[1]) // 2

                # Carve the wall and the new passage
                self.grid[wall_row][wall_col] = 0
                self.grid[neighbor[0]][neighbor[1]] = 0

                # Mark the new cell and continue exploring
                visited.add(neighbor)
                stack.append(neighbor)

            else:
                # No unvisited neighbours: backtrack
                stack.pop()

    def connect_endpoints(self):
        # Connect the start to the maze
        start_row, start_col = self.start
        self.grid[start_row][start_col] = 0
        self.grid[start_row][start_col + 1] = 0

        # Connect the goal to the maze
        goal_row, goal_col = self.goal
        self.grid[goal_row][goal_col] = 0
        self.grid[goal_row][goal_col - 1] = 0

    def generate(self):
        self.generate_recursive_backtracker()
        self.connect_endpoints()
