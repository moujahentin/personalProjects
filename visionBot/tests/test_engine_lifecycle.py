import queue
import unittest
from unittest.mock import patch

from bot.engine import Engine
from bot.models import Project


class EngineLifecycleTests(unittest.TestCase):

    def setUp(self):
        self.engine = Engine(
            Project(),
            "bot_project",
            queue.Queue(),
        )

    def tearDown(self):
        self.engine.stop()
        self.engine.wait_stopped(timeout=2)

    def fake_loop(self):
        self.engine._stop.wait()

    def test_initially_stopped(self):
        self.assertFalse(self.engine.is_running())

    def test_start_and_stop(self):
        self.engine.start()

        self.assertTrue(self.engine.is_running())

        self.engine.stop()

        self.assertTrue(
            self.engine.wait_stopped(timeout=2)
        )
        self.assertFalse(self.engine.is_running())

    def test_duplicate_start(self):
        self.engine.start()

        with patch("bot.engine.threading.Thread") as thread:
            self.engine.start()
            thread.assert_not_called()

        self.assertTrue(self.engine.is_running())

    def test_restart_after_stop(self):
        self.engine.start()
        self.engine.stop()

        self.assertTrue(
            self.engine.wait_stopped(timeout=2)
        )

        self.engine.start()
        self.assertTrue(self.engine.is_running())
        self.assertFalse(self.engine._stop.is_set())

        self.engine.stop()
        self.assertTrue(
            self.engine.wait_stopped(timeout=2)
        )

    def test_restart_clears_watcher_state(self):
        self.engine._watchers_pending.add("old")
        self.engine._watcher_attempts["old"] = 5
        self.engine._watcher_last_fire["old"] = 100
        self.engine._interrupt_q.put({"watcher_id": "old"})
        self.engine._handling_watcher = True

        self.engine.start()

        self.assertFalse(self.engine._watchers_pending)
        self.assertFalse(self.engine._watcher_attempts)
        self.assertFalse(self.engine._watcher_last_fire)
        self.assertTrue(self.engine._interrupt_q.empty())
        self.assertFalse(self.engine._handling_watcher)

    def test_restart_clears_pause(self):
        self.engine._pause.set()
        self.engine.start()

        self.assertFalse(self.engine._pause.is_set())


if __name__ == "__main__":
    unittest.main()
