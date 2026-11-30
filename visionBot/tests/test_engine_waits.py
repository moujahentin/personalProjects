import queue
import time
import threading
import unittest
from unittest.mock import patch

from bot.engine import Engine
from bot.models import Project, TemplateDef, ActionDef


class EngineWaitTests(unittest.TestCase):

    def setUp(self):
        template = TemplateDef(
            id="test",
            name="Test Template",
            file="test.png",
        )

        self.engine = Engine(
            Project(templates=[template]),
            "bot_project",
            queue.Queue(),
        )

        self.action = ActionDef(
            id="test_wait",
            type="wait_template",
            timeout_s=0,
            params={"template_id": "test"},
        )

        self.hit = {
            "score": 0.95,
            "center_x": 100,
            "center_y": 100,
        }

    def tearDown(self):
        self.engine.stop()

    def test_unlimited_wait(self):
        with patch.object(
            self.engine.matcher,
            "find_best",
            side_effect=[None, None, None, self.hit],
        ) as mock:
            self.assertTrue(
                self.engine._run_action(self.action)
            )
            self.assertEqual(mock.call_count, 4)

    def test_finite_timeout(self):
        self.action.timeout_s = 0.3

        with patch.object(
            self.engine.matcher,
            "find_best",
            return_value=None,
        ):
            start = time.monotonic()

            self.assertFalse(
                self.engine._run_action(self.action)
            )

            elapsed = time.monotonic() - start
            self.assertGreaterEqual(elapsed, 0.3)
            self.assertLess(elapsed, 1.0)

    def test_pause_resume(self):
        self.engine.pause()
        results = []

        with patch.object(
            self.engine.matcher,
            "find_best",
            return_value=self.hit,
        ) as mock:

            worker = threading.Thread(
                target=lambda: results.append(
                    self.engine._run_action(self.action)
                ),
                daemon=True,
            )

            worker.start()

            try:
                time.sleep(0.3)

                self.assertTrue(worker.is_alive())
                self.assertEqual(mock.call_count, 0)

                self.engine.resume()
                worker.join(timeout=2)

                self.assertFalse(worker.is_alive())
                self.assertEqual(results, [True])
            finally:
                self.engine.stop()
                worker.join(timeout=2)

    def test_stop_unlimited_wait(self):
        results = []

        with patch.object(
            self.engine.matcher,
            "find_best",
            return_value=None,
        ):
            worker = threading.Thread(
                target=lambda: results.append(
                    self.engine._run_action(self.action)
                ),
                daemon=True,
            )

            worker.start()

            try:
                time.sleep(0.3)
                self.engine.stop()
                worker.join(timeout=2)

                self.assertFalse(worker.is_alive())
                self.assertEqual(results, [False])
            finally:
                self.engine.stop()
                worker.join(timeout=2)


if __name__ == "__main__":
    unittest.main()
