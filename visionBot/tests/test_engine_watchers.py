import queue
import unittest
from unittest.mock import patch

from bot.engine import Engine
from bot.models import Project, WatcherDef, TemplateDef, ActionDef


class EngineWatcherTests(unittest.TestCase):

    def setUp(self):
        self.template = TemplateDef(
            id="test_template",
            name="Test Template",
            file="test.png",
        )

        self.simple = WatcherDef(
            id="simple",
            name="Simple Watcher",
            enabled=True,
            template_id=self.template.id,
            popup_type="modal",
            cooldown_s=0,
        )

        self.complex = WatcherDef(
            id="complex",
            name="Complex Watcher",
            enabled=True,
            template_id=self.template.id,
            popup_type="modal",
            cooldown_s=0,
            handler_steps=[
                ActionDef(id="step1", type="wait_template")
            ],
        )

        self.engine = Engine(
            Project(
                templates=[self.template],
                watchers=[self.simple, self.complex],
            ),
            "bot_project",
            queue.Queue(),
        )

        self.hit = {
            "score": 0.95,
            "center_x": 100,
            "center_y": 200,
        }

    def tearDown(self):
        self.engine.stop()

    def interrupt(self, watcher):
        return {
            "watcher_id": watcher.id,
            "popup_type": watcher.popup_type,
            "priority": 100,
            "hit": self.hit,
            "template_id": watcher.template_id,
        }

    def enqueue(self, watcher):
        self.engine._watchers_pending.add(watcher.id)
        self.engine._interrupt_q.put(
            self.interrupt(watcher)
        )

    def test_pending_prevents_duplicate_detection(self):
        self.engine.project.watchers = [self.simple]
        cycles = []

        def poll_sleep(seconds):
            cycles.append(seconds)
            if len(cycles) >= 3:
                self.engine._stop.set()

        with patch.object(
            self.engine.matcher,
            "find_best",
            return_value=self.hit,
        ) as matcher, patch(
            "bot.engine.time.sleep",
            side_effect=poll_sleep,
        ):
            self.engine._watcher_loop()

        self.assertEqual(matcher.call_count, 1)
        self.assertEqual(self.engine._interrupt_q.qsize(), 1)
        self.assertIn("simple", self.engine._watchers_pending)

    def test_pending_cleared_after_handler(self):
        self.enqueue(self.simple)

        with patch.object(
            self.engine,
            "_run_watcher_handler",
            return_value=True,
        ):
            self.engine._handle_interrupts(hard_only=True)

        self.assertNotIn(
            "simple", self.engine._watchers_pending
        )

    def test_no_reentrant_complex_handler(self):
        self.enqueue(self.complex)
        self.engine._handling_watcher = True

        with patch.object(
            self.engine,
            "_run_watcher_handler",
        ) as handler:
            self.engine._handle_interrupts(hard_only=True)
            handler.assert_not_called()

        self.assertEqual(self.engine._interrupt_q.qsize(), 1)

    def test_stale_detection_rejected(self):
        with patch.object(
            self.engine.matcher,
            "find_best",
            return_value=None,
        ), patch.object(self.engine, "_click") as click:

            self.assertFalse(
                self.engine._run_watcher_handler(
                    self.interrupt(self.simple)
                )
            )
            click.assert_not_called()

    def test_fresh_coordinates_used(self):
        fresh = {
            "score": 0.98,
            "center_x": 500,
            "center_y": 600,
        }

        with patch.object(
            self.engine.matcher,
            "find_best",
            side_effect=[fresh, None],
        ), patch.object(
            self.engine,
            "_click",
            return_value=True,
        ) as click:

            self.assertTrue(
                self.engine._run_watcher_handler(
                    self.interrupt(self.simple)
                )
            )

            click.assert_called_once_with(
                500, 600,
                click_type="left",
                clicks=1,
                interval=0.0,
            )

    def test_simple_interrupt_during_wait(self):
        self.enqueue(self.simple)
        self.engine._handling_watcher = True

        with patch.object(
            self.engine,
            "_run_watcher_handler",
            return_value=True,
        ) as handler:

            self.engine._handle_interrupts(
                hard_only=False,
                budget=1,
                simple_only=True,
            )

            handler.assert_called_once()

        self.assertTrue(self.engine._handling_watcher)
        self.assertEqual(self.engine._interrupt_q.qsize(), 0)

    def test_complex_interrupt_deferred_during_wait(self):
        self.enqueue(self.complex)
        self.engine._handling_watcher = True

        with patch.object(
            self.engine,
            "_run_watcher_handler",
        ) as handler:

            self.engine._handle_interrupts(
                hard_only=False,
                budget=1,
                simple_only=True,
            )

            handler.assert_not_called()

        self.assertEqual(self.engine._interrupt_q.qsize(), 1)
        self.assertIn(
            "complex", self.engine._watchers_pending
        )

    def test_attempts_reset_after_success(self):
        self.engine._watcher_attempts["simple"] = 1

        with patch.object(
            self.engine.matcher,
            "find_best",
            side_effect=[self.hit, None],
        ), patch.object(
            self.engine,
            "_click",
            return_value=True,
        ):
            self.assertTrue(
                self.engine._run_watcher_handler(
                    self.interrupt(self.simple)
                )
            )

        self.assertEqual(
            self.engine._watcher_attempts["simple"], 0
        )


if __name__ == "__main__":
    unittest.main()
