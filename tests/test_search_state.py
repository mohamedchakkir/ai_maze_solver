import unittest

from states.search_state import SearchState


class SearchStateTests(unittest.TestCase):
    def test_changing_speed_does_not_jump(self):
        state = SearchState(10, 10000)
        state.run(lambda maze: (list(range(1000)), []), None, now=0)

        state.update(1000)
        self.assertEqual(state.animation_index, 100)

        state.change_speed(2, now=1000)
        state.update(1000)
        self.assertEqual(state.animation_index, 100)  # no jump

        state.update(1100)
        self.assertEqual(state.animation_index, 120)  # twice as fast

    def test_step_back_from_completed_stays_paused(self):
        state = SearchState(10, 10000)
        state.run(lambda maze: (list(range(1000)), []), None, now=0)
        state.update(20000)

        state.step(-1, now=20000)
        state.step(-1, now=20000)
        state.update(30000)

        self.assertEqual(state.animation_index, 998)
        self.assertTrue(state.paused)
