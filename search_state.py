import time


class SearchState:
    """Result of one search run and how far its replay animation has progressed.

    Has no pygame dependency: the caller passes the current time (in ms) to
    `run` and `update`, so this class can be tested without a window.
    """

    def __init__(self, max_cell_delay, replay_duration):
        self.max_cell_delay = max_cell_delay  # slowest replay: ms per cell
        self.replay_duration = replay_duration  # target ms for a whole replay
        self.speed = 1.0  # multiplier for the replay speed
        self.clear()

    def clear(self):
        """Forget the current result and go back to the Ready state."""
        self.explored = []
        self.path = []
        self.animation_index = 0  # how many explored cells are shown
        self.searching = False  # True once a search has been run
        self.paused = False
        self.paused_at = 0  # time (ms) the replay was paused
        self.start_time = 0  # time (ms) the replay started, shifted by pauses
        self.cell_delay = self.max_cell_delay  # ms per cell for this run
        self.execution_time_ms = 0.0

    def run(self, algorithm, maze, now):
        """Run `algorithm` on `maze`, time it, and start the replay at `now` (ms)."""
        start_time = time.perf_counter()
        self.explored, self.path = algorithm(maze)
        self.execution_time_ms = (time.perf_counter() - start_time) * 1000

        # Aim for the whole replay to take `replay_duration`, but never go
        # slower than `max_cell_delay` per cell (keeps small mazes as before)
        if self.explored:
            self.cell_delay = min(
                self.max_cell_delay, self.replay_duration / len(self.explored)
            )

        self.animation_index = 0
        self.searching = True
        self.paused = False
        self.start_time = now

    @property
    def animating(self):
        """A search was run and the replay has not reached the end yet."""
        return self.searching and self.animation_index < len(self.explored)

    @property
    def completed(self):
        """A search was run and the replay has shown every explored cell."""
        return self.searching and self.animation_index >= len(self.explored)

    @property
    def effective_delay(self):
        """Ms per cell once the speed multiplier is applied."""
        return self.cell_delay / self.speed

    def toggle_pause(self, now):
        """Pause/resume at `now` (ms); only has an effect while the replay is running."""
        if not self.animating:
            return

        if self.paused:
            # Shift the start forward so the paused time does not count
            self.start_time += now - self.paused_at
        else:
            self.paused_at = now
        self.paused = not self.paused

    def update(self, now):
        """Show as many cells as fit in the time (ms) since the replay started."""
        if self.animating and not self.paused:
            cells_due = int((now - self.start_time) / self.effective_delay)
            cells_due = max(self.animation_index, cells_due)
            self.animation_index = min(len(self.explored), cells_due)

    def change_speed(self, factor, now):
        """Multiply the replay speed by `factor` without moving the replay."""
        self.speed = min(8.0, max(0.25, self.speed * factor))
        # Pretend the replay always ran at this speed
        self.start_time = now - self.animation_index * self.effective_delay
        self.paused_at = now

    def step(self, amount, now):
        """Pause and move the replay by amount cells."""
        if self.searching:
            self.paused = True
            self.animation_index = (
                min(len(self.explored), max(0, self.animation_index + amount)))
            self.start_time = now - self.animation_index * self.effective_delay
            self.paused_at = now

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
