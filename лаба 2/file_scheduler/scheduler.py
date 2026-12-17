# -*- coding: utf-8 -*-
"""Планировщик задач (шедулер): хранение задач, расписание, выполнение."""

from __future__ import annotations

import json
import time
from datetime import datetime
from pathlib import Path
from typing import Optional

from .file_operations import FileOperationError, FileOperations
from .logger import Logger
from .task import (
    OPERATIONS,
    ScheduleError,
    Task,
    compute_next_run,
)

BASE_DIR = Path(__file__).resolve().parent.parent
DEFAULT_TASKS_FILE = BASE_DIR / "tasks.json"
DEFAULT_LOG_FILE = BASE_DIR / "scheduler.log"


class Scheduler:
    """Управляет задачами: добавление, просмотр, удаление и выполнение."""

    def __init__(
        self,
        tasks_file: str | Path = DEFAULT_TASKS_FILE,
        log_file: str | Path = DEFAULT_LOG_FILE,
    ):
        self.tasks_file = Path(tasks_file)
        self.tasks_file.parent.mkdir(parents=True, exist_ok=True)
        self.logger = Logger(log_file)
        self.tasks: list[Task] = []
        self._load_tasks()

    # ------------------------- сохранение и загрузка -------------------------
    def _load_tasks(self) -> None:
        if not self.tasks_file.exists():
            self.tasks = []
            return
        try:
            raw = self.tasks_file.read_text(encoding="utf-8")
            data = json.loads(raw) if raw.strip() else []
            self.tasks = [Task.from_dict(item) for item in data]
        except (
            OSError, json.JSONDecodeError, KeyError, TypeError, ValueError
        ) as exc:
            raise RuntimeError(
                f"Не удалось прочитать файл задач '{self.tasks_file}': {exc}"
            ) from exc

    def _save_tasks(self) -> None:
        data = [task.to_dict() for task in self.tasks]
        temp_file = self.tasks_file.with_name(self.tasks_file.name + ".tmp")
        temp_file.write_text(
            json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        temp_file.replace(self.tasks_file)

    # ------------------------------ управление -------------------------------
    def _next_id(self) -> int:
        return max((task.id for task in self.tasks), default=0) + 1

    def add_task(
        self,
        operation: str,
        source: str,
        schedule: str,
        destination: Optional[str] = None,
    ) -> Task:
        """Добавляет задачу и вычисляет время её первого выполнения."""
        operation = (operation or "").strip().lower()
        if operation not in OPERATIONS:
            raise ValueError(
                f"неизвестная операция '{operation}'; "
                f"допустимы: {', '.join(OPERATIONS)}"
            )
        if operation in ("copy", "move") and not destination:
            raise ValueError(
                f"для операции '{operation}' необходимо указать "
                "назначение (--destination)"
            )
        next_run = compute_next_run(schedule, datetime.now())
        task = Task(
            id=self._next_id(),
            operation=operation,
            source=str(source),
            destination=str(destination) if destination else None,
            schedule=schedule.strip(),
            next_run=next_run.isoformat(timespec="seconds"),
        )
        self.tasks.append(task)
        self._save_tasks()
        return task

    def get_task(self, task_id: int) -> Optional[Task]:
        for task in self.tasks:
            if task.id == task_id:
                return task
        return None

    def remove_task(self, task_id: int) -> Optional[Task]:
        task = self.get_task(task_id)
        if task is None:
            return None
        self.tasks.remove(task)
        self._save_tasks()
        return task

    # ------------------------------ выполнение -------------------------------
    def _advance_schedule(self, task: Task, now: datetime) -> None:
        """Переносит время следующего выполнения задачи после её запуска."""
        if task.schedule.strip().lower().startswith("once:"):
            task.enabled = False
            task.next_run = None
            return
        try:
            task.next_run = compute_next_run(task.schedule, now).isoformat(
                timespec="seconds"
            )
        except ScheduleError:
            task.enabled = False
            task.next_run = None

    def run_task(self, task: Task, now: Optional[datetime] = None) -> bool:
        """Выполняет задачу, пишет результат в журнал и сохраняет состояние."""
        now = now or datetime.now()
        try:
            if task.operation == "copy":
                result = FileOperations.copy(task.source, task.destination)
            elif task.operation == "move":
                result = FileOperations.move(task.source, task.destination)
            elif task.operation == "delete":
                result = FileOperations.delete(task.source)
            elif task.operation == "archive":
                result = FileOperations.archive(task.source, task.destination)
            else:
                raise FileOperationError(
                    f"неизвестная операция: {task.operation}"
                )
        except FileOperationError as exc:
            task.last_run = now.isoformat(timespec="seconds")
            self._advance_schedule(task, now)
            self.logger.log(task, "ERROR", str(exc))
            self._save_tasks()
            return False

        task.last_run = now.isoformat(timespec="seconds")
        self._advance_schedule(task, now)
        self.logger.log(task, "SUCCESS", f"результат: {result}")
        self._save_tasks()
        return True

    def run_pending(
        self, now: Optional[datetime] = None
    ) -> list[tuple[Task, bool]]:
        """Выполняет все включённые задачи, время которых наступило."""
        now = now or datetime.now()
        results: list[tuple[Task, bool]] = []
        for task in list(self.tasks):
            if not task.enabled or not task.next_run:
                continue
            try:
                due_time = datetime.fromisoformat(task.next_run)
            except ValueError:
                continue
            if due_time <= now:
                ok = self.run_task(task, now)
                results.append((task, ok))
        return results

    def start(
        self,
        poll_interval: float = 1.0,
        duration: Optional[float] = None,
        max_iterations: Optional[int] = None,
    ) -> None:
        """Запускает цикл шедулера: периодически проверяет и выполняет
        задачи."""
        print(
            "Шедулер запущен. Проверка задач каждые "
            f"{poll_interval:g} с. Для остановки нажмите Ctrl+C."
        )
        started = time.monotonic()
        iterations = 0
        try:
            while True:
                results = self.run_pending()
                for task, ok in results:
                    status = "выполнена" if ok else "завершилась с ошибкой"
                    print(
                        f"[{datetime.now():%Y-%m-%d %H:%M:%S}] "
                        f"Задача #{task.id} ({task.operation}) {status}."
                    )
                iterations += 1
                if max_iterations is not None and iterations >= max_iterations:
                    break
                if (
                    duration is not None
                    and time.monotonic() - started >= duration
                ):
                    break
                time.sleep(poll_interval)
        except KeyboardInterrupt:
            print("\nРабота шедулера остановлена пользователем.")
        finally:
            print("Шедулер остановлен.")
