import queue
import time
import unittest
from unittest.mock import patch

from bot.engine import Engine
from bot.models import Project, ActionDef


class EngineActionTests(unittest.TestCase):

    def setUp(self):
        self.engine = Engine(Project(), "bot_project", queue.Queue())

        self.action = ActionDef(
            id="test_retry",
            type="click_template",
            timeout_s=5,
            max_retries=2,
            params={
                "template_id": "test",
                "post_delay": 0,
            },
        )

    def check_attempts(self, outcomes, expected, attempts):
        with patch.object(
            self.engine,
            "_click_template",
            side_effect=outcomes,
        ) as mock:
            self.assertEqual(
                self.engine._run_action(self.action),
                expected,
            )
            self.assertEqual(mock.call_count, attempts)

    def test_immediate_success(self):
        self.check_attempts([True], True, 1)

    def test_second_attempt(self):
        self.check_attempts([False, True], True, 2)

    def test_third_attempt(self):
        self.check_attempts([False, False, True], True, 3)

    def test_all_attempts_fail(self):
        self.check_attempts([False, False, False], False, 3)

    def test_timeout(self):
        self.action.timeout_s = 0.1
        self.action.max_retries = 100

        with patch.object(
            self.engine,
            "_click_template",
            return_value=False,
        ) as mock:
            start = time.monotonic()

            self.assertFalse(
                self.engine._run_action(self.action)
            )

            self.assertLess(time.monotonic() - start, 0.5)
            self.assertEqual(mock.call_count, 1)

    def test_input_lock_released(self):
        self.check_attempts([False, True], True, 2)
        self.assertFalse(self.engine._lock_input._is_owned())

    def test_no_unknown_action_warning(self):
        self.check_attempts([False, False, False], False, 3)

        while not self.engine.event_q.empty():
            event = self.engine.event_q.get_nowait()
            self.assertNotIn(
                "Unknown action type",
                event.message,
            )


if __name__ == "__main__":
    unittest.main()
