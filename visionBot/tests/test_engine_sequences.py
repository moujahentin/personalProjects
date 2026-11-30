import queue
import unittest
from unittest.mock import patch

from bot.engine import Engine
from bot.models import Project, ActionDef


class EngineSequenceTests(unittest.TestCase):

    def setUp(self):
        self.engine = Engine(
            Project(),
            "bot_project",
            queue.Queue(),
        )

    def tearDown(self):
        self.engine.stop()

    def make_steps(self, policies):
        return [
            ActionDef(
                id=f"step_{i}",
                type="click_template",
                on_fail=policy,
            )
            for i, policy in enumerate(policies)
        ]

    def messages(self):
        result = []
        while not self.engine.event_q.empty():
            result.append(
                self.engine.event_q.get_nowait().message
            )
        return result

    def assert_log(self, expected):
        logs = self.messages()
        self.assertTrue(
            any(expected in message for message in logs),
            logs,
        )

    def check_sequence(self, outcomes, policies, ok, log):
        steps = self.make_steps(policies)

        with patch.object(
            self.engine,
            "_run_action",
            side_effect=outcomes,
        ):
            self.assertEqual(
                self.engine._run_steps(
                    steps, {"mode": "test"}
                ),
                ok,
            )

        self.assert_log(log)

    def test_success(self):
        self.check_sequence(
            [True, True, True],
            ["stop", "stop", "stop"],
            True,
            "SUCCESS | completed=3 | skipped=0",
        )

    def test_partial(self):
        self.check_sequence(
            [True, False, True],
            ["stop", "skip", "stop"],
            True,
            "PARTIAL | completed=2 | skipped=1",
        )

    def test_failed(self):
        self.check_sequence(
            [True, False],
            ["stop", "stop", "stop"],
            False,
            "FAILED | completed=1 | skipped=0",
        )

    def test_all_steps_skipped(self):
        self.check_sequence(
            [False, False],
            ["skip", "skip"],
            True,
            "PARTIAL | completed=0 | skipped=2",
        )

    def test_cancelled_before_execution(self):
        self.engine._stop.set()

        with patch.object(
            self.engine, "_run_action"
        ) as action:
            self.assertFalse(
                self.engine._run_steps(
                    self.make_steps(["stop"]),
                    {"mode": "test"},
                )
            )
            action.assert_not_called()

        self.assert_log("Sequence result: CANCELLED")

    def test_cancelled_during_execution(self):
        def stop_action(action):
            self.engine._stop.set()
            return False

        with patch.object(
            self.engine,
            "_run_action",
            side_effect=stop_action,
        ):
            self.assertFalse(
                self.engine._run_steps(
                    self.make_steps(["skip"]),
                    {"mode": "test"},
                )
            )

        logs = self.messages()

        self.assertTrue(
            any("Sequence result: CANCELLED" in m for m in logs)
        )
        self.assertFalse(
            any("Sequence result: PARTIAL" in m for m in logs)
        )

    def test_sequence_timeout(self):
        with patch(
            "bot.engine.time.monotonic",
            side_effect=[0, 100],
        ):
            self.assertFalse(
                self.engine._run_steps(
                    self.make_steps(["stop"]),
                    {"mode": "test"},
                    max_duration_s=10,
                )
            )

        self.assert_log("Sequence result: TIMEOUT")

    def test_unlimited_sequence_duration(self):
        with patch.object(
            self.engine,
            "_run_action",
            return_value=True,
        ):
            self.assertTrue(
                self.engine._run_steps(
                    self.make_steps(["stop"]),
                    {"mode": "test"},
                    max_duration_s=0,
                )
            )

        self.assert_log("Sequence result: SUCCESS")


if __name__ == "__main__":
    unittest.main()
