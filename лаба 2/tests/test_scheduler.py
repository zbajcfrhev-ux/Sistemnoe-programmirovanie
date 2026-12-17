# -*- coding: utf-8 -*-
"""Модульные тесты файлового шедулера (стандартная библиотека unittest)."""

from __future__ import annotations

import json
import tempfile
import unittest
import zipfile
from datetime import datetime, timedelta
from pathlib import Path

from file_scheduler import (
    FileOperationError,
    FileOperations,
    ScheduleError,
    Scheduler,
    compute_next_run,
    describe_schedule,
)


class ScheduleTests(unittest.TestCase):
    def test_daily_before_time(self):
        now = datetime(2026, 12, 17, 9, 30)
        self.assertEqual(compute_next_run("daily:10:00", now), datetime(2026, 12, 17, 10, 0))

    def test_daily_after_time(self):
        now = datetime(2026, 12, 17, 11, 0)
        self.assertEqual(compute_next_run("daily:10:00", now), datetime(2026, 12, 18, 10, 0))

    def test_daily_exact_time_moves_to_next_day(self):
        now = datetime(2026, 12, 17, 10, 0)
        self.assertEqual(compute_next_run("daily:10:00", now), datetime(2026, 12, 18, 10, 0))

    def test_weekly_same_day_before_time(self):
        now = datetime(2026, 12, 17, 10, 0)  # четверг
        self.assertEqual(
            compute_next_run("weekly:thu:18:30", now), datetime(2026, 12, 17, 18, 30)
        )

    def test_weekly_same_day_after_time(self):
        now = datetime(2026, 12, 17, 19, 0)
        self.assertEqual(
            compute_next_run("weekly:thu:18:30", now), datetime(2026, 12, 24, 18, 30)
        )

    def test_weekly_other_day(self):
        now = datetime(2026, 12, 17, 10, 0)  # четверг
        self.assertEqual(
            compute_next_run("weekly:mon:09:00", now), datetime(2026, 12, 21, 9, 0)
        )

    def test_monthly_current_month(self):
        now = datetime(2026, 12, 17, 10, 0)
        self.assertEqual(
            compute_next_run("monthly:25:08:15", now), datetime(2026, 12, 25, 8, 15)
        )

    def test_monthly_next_month(self):
        now = datetime(2026, 12, 17, 10, 0)
        self.assertEqual(
            compute_next_run("monthly:1:09:00", now), datetime(2027, 1, 1, 9, 0)
        )

    def test_monthly_clamps_to_last_day(self):
        now = datetime(2026, 2, 10, 10, 0)
        self.assertEqual(
            compute_next_run("monthly:31:12:00", now), datetime(2026, 2, 28, 12, 0)
        )

    def test_once(self):
        now = datetime(2026, 12, 17, 10, 0)
        self.assertEqual(
            compute_next_run("once:2026-12-31:23:59", now), datetime(2026, 12, 31, 23, 59)
        )

    def test_interval(self):
        now = datetime(2026, 12, 17, 10, 0)
        self.assertEqual(
            compute_next_run("interval:30s", now), datetime(2026, 12, 17, 10, 0, 30)
        )
        self.assertEqual(
            compute_next_run("interval:2h", now), datetime(2026, 12, 17, 12, 0)
        )
        self.assertEqual(
            compute_next_run("interval:1d", now), datetime(2026, 12, 18, 10, 0)
        )

    def test_invalid_schedules(self):
        now = datetime(2026, 12, 17, 10, 0)
        invalid = [
            "daily:25:00",
            "daily:10:60",
            "weekly:xyz:10:00",
            "weekly:mon",
            "monthly:32:10:00",
            "monthly:0:10:00",
            "once:2026-13-01:10:00",
            "once:2026-12-31",
            "interval:0s",
            "interval:abc",
            "hourly:10:00",
            "daily",
            "",
        ]
        for schedule in invalid:
            with self.subTest(schedule=schedule):
                with self.assertRaises(ScheduleError):
                    compute_next_run(schedule, now)

    def test_describe_schedule(self):
        self.assertEqual(describe_schedule("daily:10:00"), "ежедневно в 10:00")
        self.assertIn("понедельник", describe_schedule("weekly:mon:09:00"))
        self.assertIn("ежемесячно", describe_schedule("monthly:1:09:00"))
        self.assertIn("однократно", describe_schedule("once:2026-12-31:23:59"))
        self.assertEqual(describe_schedule("interval:30s"), "каждые 30 с")


class FileOperationsTests(unittest.TestCase):
    def setUp(self):
        self._temp = tempfile.TemporaryDirectory()
        self.root = Path(self._temp.name)
        self.src_file = self.root / "source" / "hello.txt"
        self.src_file.parent.mkdir(parents=True)
        self.src_file.write_text("Привет, шедулер!", encoding="utf-8")

    def tearDown(self):
        self._temp.cleanup()

    def test_copy_file_to_directory(self):
        dest_dir = self.root / "backup"
        dest_dir.mkdir()
        result = FileOperations.copy(self.src_file, dest_dir)
        self.assertEqual(result, dest_dir / "hello.txt")
        self.assertTrue(result.exists())
        self.assertEqual(result.read_text(encoding="utf-8"), "Привет, шедулер!")
        self.assertTrue(self.src_file.exists())

    def test_copy_file_to_new_path(self):
        result = FileOperations.copy(self.src_file, self.root / "new" / "copy.txt")
        self.assertEqual(result, self.root / "new" / "copy.txt")
        self.assertEqual(result.read_text(encoding="utf-8"), "Привет, шедулер!")

    def test_copy_directory(self):
        docs = self.root / "docs"
        (docs / "sub").mkdir(parents=True)
        (docs / "a.txt").write_text("A", encoding="utf-8")
        (docs / "sub" / "b.txt").write_text("B", encoding="utf-8")
        result = FileOperations.copy(docs, self.root / "docs_copy")
        self.assertTrue((result / "a.txt").exists())
        self.assertTrue((result / "sub" / "b.txt").exists())

    def test_move_file(self):
        result = FileOperations.move(self.src_file, self.root / "moved" / "hello.txt")
        self.assertFalse(self.src_file.exists())
        self.assertTrue(result.exists())
        self.assertEqual(result.read_text(encoding="utf-8"), "Привет, шедулер!")

    def test_delete_file_and_directory(self):
        FileOperations.delete(self.src_file)
        self.assertFalse(self.src_file.exists())
        docs = self.root / "docs"
        (docs / "sub").mkdir(parents=True)
        (docs / "sub" / "b.txt").write_text("B", encoding="utf-8")
        FileOperations.delete(docs)
        self.assertFalse(docs.exists())

    def test_archive_file(self):
        archive = FileOperations.archive(self.src_file, self.root / "archives" / "hello.zip")
        self.assertTrue(archive.exists())
        with zipfile.ZipFile(archive) as zf:
            self.assertEqual(zf.namelist(), ["hello.txt"])
            self.assertEqual(zf.read("hello.txt").decode("utf-8"), "Привет, шедулер!")
        self.assertTrue(self.src_file.exists())

    def test_archive_directory(self):
        docs = self.root / "docs"
        (docs / "sub").mkdir(parents=True)
        (docs / "a.txt").write_text("A", encoding="utf-8")
        (docs / "sub" / "b.txt").write_text("B", encoding="utf-8")
        archive = FileOperations.archive(docs, self.root / "archives")
        self.assertEqual(archive, self.root / "archives" / "docs.zip")
        with zipfile.ZipFile(archive) as zf:
            names = set(zf.namelist())
            self.assertEqual(names, {"docs/a.txt", "docs/sub/b.txt"})

    def test_archive_default_destination(self):
        archive = FileOperations.archive(self.src_file)
        self.assertEqual(archive, self.src_file.parent / "hello.txt.zip")
        self.assertTrue(archive.exists())

    def test_missing_source_raises(self):
        missing = self.root / "missing.txt"
        with self.assertRaises(FileOperationError):
            FileOperations.copy(missing, self.root / "x.txt")
        with self.assertRaises(FileOperationError):
            FileOperations.move(missing, self.root / "x.txt")
        with self.assertRaises(FileOperationError):
            FileOperations.delete(missing)
        with self.assertRaises(FileOperationError):
            FileOperations.archive(missing)


class SchedulerTests(unittest.TestCase):
    def setUp(self):
        self._temp = tempfile.TemporaryDirectory()
        self.root = Path(self._temp.name)
        self.tasks_file = self.root / "tasks.json"
        self.log_file = self.root / "scheduler.log"
        self.scheduler = Scheduler(self.tasks_file, self.log_file)
        self.source = self.root / "data.txt"
        self.source.write_text("данные", encoding="utf-8")

    def tearDown(self):
        self._temp.cleanup()

    def test_add_task_and_persistence(self):
        task = self.scheduler.add_task(
            "copy", str(self.source), "daily:10:00", str(self.root / "backup")
        )
        self.assertEqual(task.id, 1)
        self.assertIsNotNone(task.next_run)
        self.assertTrue(self.tasks_file.exists())

        reloaded = Scheduler(self.tasks_file, self.log_file)
        self.assertEqual(len(reloaded.tasks), 1)
        self.assertEqual(reloaded.tasks[0].operation, "copy")
        self.assertEqual(reloaded.tasks[0].schedule, "daily:10:00")

        data = json.loads(self.tasks_file.read_text(encoding="utf-8"))
        self.assertEqual(data[0]["id"], 1)
        self.assertEqual(data[0]["operation"], "copy")

    def test_add_task_validation(self):
        with self.assertRaises(ValueError):
            self.scheduler.add_task("unknown", str(self.source), "daily:10:00", str(self.root))
        with self.assertRaises(ValueError):
            self.scheduler.add_task("copy", str(self.source), "daily:10:00")
        with self.assertRaises(ScheduleError):
            self.scheduler.add_task("copy", str(self.source), "daily:99:00", str(self.root))

    def test_remove_task(self):
        task = self.scheduler.add_task("delete", str(self.source), "daily:10:00")
        removed = self.scheduler.remove_task(task.id)
        self.assertIsNotNone(removed)
        self.assertEqual(len(self.scheduler.tasks), 0)
        self.assertIsNone(self.scheduler.remove_task(999))
        reloaded = Scheduler(self.tasks_file, self.log_file)
        self.assertEqual(reloaded.tasks, [])

    def test_run_copy_success_and_logging(self):
        dest_dir = self.root / "backup"
        task = self.scheduler.add_task("copy", str(self.source), "daily:10:00", str(dest_dir))
        ok = self.scheduler.run_task(task, now=datetime(2026, 12, 17, 10, 0))
        self.assertTrue(ok)
        self.assertTrue((dest_dir / "data.txt").exists())
        self.assertEqual(task.last_run, "2026-12-17T10:00:00")
        self.assertEqual(task.next_run, "2026-12-18T10:00:00")

        lines = self.scheduler.logger.read()
        self.assertEqual(len(lines), 1)
        self.assertIn("Задача #1", lines[0])
        self.assertIn("статус: SUCCESS", lines[0])
        self.assertIn("2026-12-17", lines[0])

    def test_run_missing_source_logs_error(self):
        task = self.scheduler.add_task(
            "copy", str(self.root / "missing.txt"), "daily:10:00", str(self.root / "backup")
        )
        ok = self.scheduler.run_task(task, now=datetime(2026, 12, 17, 10, 0))
        self.assertFalse(ok)
        lines = self.scheduler.logger.read()
        self.assertIn("статус: ERROR", lines[0])
        self.assertIn("источник не найден", lines[0])

    def test_run_pending_executes_only_due_tasks(self):
        due_task = self.scheduler.add_task(
            "copy", str(self.source), "daily:10:00", str(self.root / "backup1")
        )
        future_task = self.scheduler.add_task(
            "copy", str(self.source), "interval:60s", str(self.root / "backup2")
        )
        now = datetime(2026, 12, 17, 12, 0)
        due_task.next_run = (now - timedelta(seconds=1)).isoformat(timespec="seconds")
        future_task.next_run = (now + timedelta(seconds=30)).isoformat(timespec="seconds")

        results = self.scheduler.run_pending(now=now)
        self.assertEqual([(t.id, ok) for t, ok in results], [(due_task.id, True)])
        self.assertTrue((self.root / "backup1" / "data.txt").exists())
        self.assertFalse((self.root / "backup2" / "data.txt").exists())
        self.assertIsNone(future_task.last_run)

    def test_once_task_disabled_after_run(self):
        task = self.scheduler.add_task(
            "archive", str(self.source), "once:2026-12-20:12:00", str(self.root / "arch")
        )
        self.assertTrue(task.enabled)
        now = datetime(2026, 12, 20, 12, 0, 1)
        task.next_run = "2026-12-20T12:00:00"
        results = self.scheduler.run_pending(now=now)
        self.assertEqual(len(results), 1)
        self.assertTrue(results[0][1])
        self.assertFalse(task.enabled)
        self.assertIsNone(task.next_run)
        self.assertTrue((self.root / "arch" / "data.txt.zip").exists())


if __name__ == "__main__":
    unittest.main(verbosity=2)
