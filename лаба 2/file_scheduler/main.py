# -*- coding: utf-8 -*-
"""Консольный интерфейс файлового шедулера."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

try:
    from .scheduler import Scheduler
    from .task import ScheduleError, describe_schedule
except ImportError:  # запуск как обычного скрипта: python main.py
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    from file_scheduler.scheduler import Scheduler
    from file_scheduler.task import ScheduleError, describe_schedule


def format_task(task) -> str:
    destination = task.destination or "—"
    status = "активна" if task.enabled else "отключена"
    next_run = task.next_run or "—"
    last_run = task.last_run or "—"
    return (
        f"#{task.id} | операция: {task.operation} ({task.operation_ru})\n"
        f"    расписание: {task.schedule} — {describe_schedule(task.schedule)}\n"
        f"    источник: {task.source}\n"
        f"    назначение: {destination}\n"
        f"    следующее выполнение: {next_run}\n"
        f"    последнее выполнение: {last_run}\n"
        f"    статус: {status}"
    )


def cmd_add(scheduler: Scheduler, args: argparse.Namespace) -> int:
    try:
        task = scheduler.add_task(
            operation=args.operation,
            source=args.source,
            schedule=args.schedule,
            destination=args.destination,
        )
    except (ValueError, ScheduleError) as exc:
        print(f"Ошибка: {exc}")
        return 1
    print("Задача добавлена:")
    print(format_task(task))
    return 0


def cmd_view(scheduler: Scheduler, args: argparse.Namespace) -> int:
    if not scheduler.tasks:
        print("Список задач пуст.")
        return 0
    print(f"Всего задач: {len(scheduler.tasks)}")
    for index, task in enumerate(scheduler.tasks):
        if index:
            print("-" * 60)
        print(format_task(task))
    return 0


def cmd_delete(scheduler: Scheduler, args: argparse.Namespace) -> int:
    task = scheduler.remove_task(args.task_id)
    if task is None:
        print(f"Ошибка: задача #{args.task_id} не найдена.")
        return 1
    print(f"Задача #{task.id} ({task.operation}) удалена.")
    return 0


def cmd_run(scheduler: Scheduler, args: argparse.Namespace) -> int:
    task = scheduler.get_task(args.task_id)
    if task is None:
        print(f"Ошибка: задача #{args.task_id} не найдена.")
        return 1
    ok = scheduler.run_task(task)
    if ok:
        print(f"Задача #{task.id} ({task.operation}) выполнена успешно.")
        print(f"Следующее выполнение: {task.next_run or '—'}")
        return 0
    print(
        f"Задача #{task.id} ({task.operation}) завершилась с ошибкой. "
        "Подробности в журнале."
    )
    return 1


def cmd_run_pending(scheduler: Scheduler, args: argparse.Namespace) -> int:
    results = scheduler.run_pending()
    if not results:
        print("Нет задач, готовых к выполнению.")
        return 0
    for task, ok in results:
        status = "выполнена успешно" if ok else "завершилась с ошибкой"
        print(f"Задача #{task.id} ({task.operation}) {status}.")
    return 0


def cmd_start(scheduler: Scheduler, args: argparse.Namespace) -> int:
    scheduler.start(
        poll_interval=args.poll,
        duration=args.duration,
        max_iterations=args.iterations,
    )
    return 0


def cmd_logs(scheduler: Scheduler, args: argparse.Namespace) -> int:
    lines = scheduler.logger.read(limit=args.limit)
    if not lines:
        print("Журнал пуст.")
        return 0
    for line in lines:
        print(line)
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="scheduler",
        description=(
            "Файловый шедулер: планирование операций с файлами по расписанию."
        ),
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    p_add = subparsers.add_parser("add", help="добавить задачу")
    p_add.add_argument(
        "-o", "--operation", required=True,
        choices=["copy", "move", "delete", "archive"],
        help="операция над файлами",
    )
    p_add.add_argument(
        "-s", "--source", required=True, help="исходный файл или каталог"
    )
    p_add.add_argument(
        "-d", "--destination",
        help=(
            "назначение (для copy/move обязательно; для archive — путь "
            "к zip-архиву или каталогу)"
        ),
    )
    p_add.add_argument(
        "-t", "--schedule", required=True,
        help=(
            "расписание: daily:ЧЧ:ММ, weekly:day:ЧЧ:ММ (day: mon..sun), "
            "monthly:ДД:ЧЧ:ММ, once:ГГГГ-ММ-ДД:ЧЧ:ММ, interval:N{s|m|h|d}"
        ),
    )
    p_add.set_defaults(func=cmd_add)

    p_view = subparsers.add_parser("view", help="просмотреть список задач")
    p_view.set_defaults(func=cmd_view)

    p_delete = subparsers.add_parser("delete", help="удалить задачу по номеру")
    p_delete.add_argument(
        "--id", type=int, required=True, dest="task_id", help="номер задачи"
    )
    p_delete.set_defaults(func=cmd_delete)

    p_run = subparsers.add_parser("run", help="выполнить задачу немедленно")
    p_run.add_argument(
        "--id", type=int, required=True, dest="task_id", help="номер задачи"
    )
    p_run.set_defaults(func=cmd_run)

    p_pending = subparsers.add_parser(
        "run-pending", help="выполнить все задачи, время которых наступило"
    )
    p_pending.set_defaults(func=cmd_run_pending)

    p_start = subparsers.add_parser(
        "start", help="запустить шедулер (цикл проверки задач)"
    )
    p_start.add_argument(
        "--poll", type=float, default=1.0,
        help="интервал проверки в секундах (по умолчанию 1)",
    )
    p_start.add_argument(
        "--duration", type=float, default=None,
        help="ограничить время работы шедулера секундами (для тестирования)",
    )
    p_start.add_argument(
        "--iterations", type=int, default=None,
        help="ограничить число циклов проверки (для тестирования)",
    )
    p_start.set_defaults(func=cmd_start)

    p_logs = subparsers.add_parser("logs", help="показать записи журнала")
    p_logs.add_argument(
        "-n", "--limit", type=int, default=20,
        help="сколько последних записей показать",
    )
    p_logs.set_defaults(func=cmd_logs)

    return parser


def main(argv: "list[str] | None" = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        scheduler = Scheduler()
    except RuntimeError as exc:
        print(f"Ошибка: {exc}")
        return 1
    return args.func(scheduler, args)


if __name__ == "__main__":
    sys.exit(main())
