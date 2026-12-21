class GenerationState:
    """How far the maze-generation replay has progressed.

    Works like SearchState: the maze is generated instantly, and this class
    reveals its recorded steps over time. No pygame dependency.
    """

    def __init__(self, max_step_delay, replay_duration):
        self.max_step_delay = max_step_delay  # slowest replay: ms per step
        self.replay_duration = replay_duration  # target ms for a whole replay
        self.steps = []
        self.animation_index = 0  # how many steps are shown
        self.start_time = 0
        self.step_delay = max_step_delay

    def start(self, steps, now):
        """Start replaying `steps` at `now` (ms)."""
        self.steps = steps
        self.animation_index = 0
        self.start_time = now
        if steps:
            self.step_delay = min(
                self.max_step_delay, self.replay_duration / len(steps)
            )

    @property
    def animating(self):
        return self.animation_index < len(self.steps)

    def update(self, now):
        """Show as many steps as fit in the time (ms) since the replay started."""
        if self.animating:
            steps_due = int((now - self.start_time) / self.step_delay)
            self.animation_index = min(len(self.steps), steps_due)
