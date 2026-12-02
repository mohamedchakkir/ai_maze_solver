import time


class SearchState:
    """Result of one search run and how far its replay animation has progressed.

    Has no pygame dependency: the caller passes the current time (in ms) to
    `run` and `update`, so this class can be tested without a window.
    """

    def __init__(self, animation_delay):
        self.animation_delay = animation_delay  # ms between animation steps
        self.clear()

    def clear(self):
        """Forget the current result and go back to the Ready state."""
        self.explored = []
        self.path = []
        self.animation_index = 0  # how many explored cells are shown
        self.searching = False  # True once a search has been run
        self.paused = False
        self.last_step_time = 0
        self.execution_time_ms = 0.0

    def run(self, algorithm, maze, now):
        """Run `algorithm` on `maze`, time it, and start the replay at `now` (ms)."""
        start_time = time.perf_counter()
        self.explored, self.path = algorithm(maze)
        self.execution_time_ms = (time.perf_counter() - start_time) * 1000

        self.animation_index = 0
        self.searching = True
        self.paused = False
        self.last_step_time = now

    @property
    def animating(self):
        """A search was run and the replay has not reached the end yet."""
        return self.searching and self.animation_index < len(self.explored)

    @property
    def completed(self):
        """A search was run and the replay has shown every explored cell."""
        return self.searching and self.animation_index >= len(self.explored)

    def toggle_pause(self):
        """Pause/resume; only has an effect while the replay is running."""
        if self.animating:
            self.paused = not self.paused

    def update(self, now):
        """Advance the replay by one cell if enough time (ms) has passed."""
        if (
            self.animating
            and not self.paused
            and now - self.last_step_time >= self.animation_delay
        ):
            self.animation_index += 1
            self.last_step_time = now

    @property
    def visible_explored(self):
        return self.explored[: self.animation_index]

    @property
    def visible_path(self):
        """The path is only revealed after the replay finishes."""
        return self.path if self.completed else []

    @property
    def path_moves(self):
        """Number of moves in the shown path (cells - 1), or 0 if none is shown."""
        return len(self.path) - 1 if self.visible_path else 0

    @property
    def shown_time_ms(self):
        """Algorithm time, shown only once the replay has finished."""
        return self.execution_time_ms if self.completed else 0
