# -*- coding: utf-8 -*-
"""Модель задачи шедулера и разбор строки расписания."""

from __future__ import annotations

import calendar
import re
from dataclasses import asdict, dataclass, field
from datetime import datetime, timedelta
from typing import Optional

OPERATIONS = ("copy", "move", "delete", "archive")

OPERATIONS_RU = {
    "copy": "копирование",
    "move": "перемещение",
    "delete": "удаление",
    "archive": "архивирование",
}

WEEKDAYS = {
    "mon": 0, "tue": 1, "wed": 2, "thu": 3, "fri": 4, "sat": 5, "sun": 6,
}

WEEKDAYS_RU = {
    "mon": "понедельник",
    "tue": "вторник",
    "wed": "среда",
    "thu": "четверг",
    "fri": "пятница",
    "sat": "суббота",
    "sun": "воскресенье",
}

INTERVAL_UNITS = {
    "s": ("с", timedelta(seconds=1)),
    "m": ("мин", timedelta(minutes=1)),
    "h": ("ч", timedelta(hours=1)),
    "d": ("дн", timedelta(days=1)),
}


class ScheduleError(ValueError):
    """Исключение при неверном формате расписания."""


def _parse_time(time_part: str) -> tuple[int, int]:
    """Разбирает время в формате ЧЧ:ММ и возвращает (часы, минуты)."""
    match = re.fullmatch(r"(\d{1,2}):(\d{2})", time_part.strip())
    if not match:
        raise ScheduleError(
            f"неверный формат времени '{time_part}', ожидается ЧЧ:ММ"
        )
    hours, minutes = int(match.group(1)), int(match.group(2))
    if not (0 <= hours <= 23 and 0 <= minutes <= 59):
        raise ScheduleError(
            f"недопустимое время '{time_part}': часы 00–23, минуты 00–59"
        )
    return hours, minutes


def compute_next_run(schedule: str, now: Optional[datetime] = None) -> datetime:
    """Вычисляет ближайший момент выполнения задачи после момента now.

    Поддерживаемые форматы расписания:
      daily:HH:MM                 — ежедневно в указанное время;
      weekly:day:HH:MM            — еженедельно (day: mon..sun);
      monthly:DD:HH:MM            — ежемесячно в указанный день месяца;
      once:YYYY-MM-DD:HH:MM      — однократно в указанные дату и время;
      interval:N{s|m|h|d}        — каждые N секунд/минут/часов/дней.
    """
    now = now or datetime.now()
    schedule = (schedule or "").strip()
    kind, sep, rest = schedule.partition(":")
    kind = kind.lower()

    if not sep:
        raise ScheduleError(
            f"неверное расписание '{schedule}': укажите тип и параметры через ':'"
        )

    if kind == "daily":
        hours, minutes = _parse_time(rest)
        candidate = now.replace(hour=hours, minute=minutes, second=0, microsecond=0)
        if candidate <= now:
            candidate += timedelta(days=1)
        return candidate

    if kind == "weekly":
        parts = rest.split(":")
        if len(parts) != 3:
            raise ScheduleError(
                f"неверное расписание '{schedule}': ожидается weekly:day:ЧЧ:ММ"
            )
        day_name = parts[0].strip().lower()
        if day_name not in WEEKDAYS:
            raise ScheduleError(
                f"неизвестный день недели '{parts[0]}', используйте mon..sun"
            )
        hours, minutes = _parse_time(parts[1] + ":" + parts[2])
        days_ahead = (WEEKDAYS[day_name] - now.weekday()) % 7
        candidate = (now + timedelta(days=days_ahead)).replace(
            hour=hours, minute=minutes, second=0, microsecond=0
        )
        if candidate <= now:
            candidate += timedelta(days=7)
        return candidate

    if kind == "monthly":
        parts = rest.split(":")
        if len(parts) != 3:
            raise ScheduleError(
                f"неверное расписание '{schedule}': ожидается monthly:ДД:ЧЧ:ММ"
            )
        try:
            day = int(parts[0])
        except ValueError as exc:
            raise ScheduleError(
                f"неверный день месяца '{parts[0]}' в расписании '{schedule}'"
            ) from exc
        if not 1 <= day <= 31:
            raise ScheduleError(
                f"день месяца должен быть от 1 до 31, получено {day}"
            )
        hours, minutes = _parse_time(parts[1] + ":" + parts[2])
        year, month = now.year, now.month
        for _ in range(13):
            last_day = calendar.monthrange(year, month)[1]
            actual_day = min(day, last_day)
            candidate = datetime(year, month, actual_day, hours, minutes)
            if candidate > now:
                return candidate
            month += 1
            if month > 12:
                month = 1
                year += 1
        raise ScheduleError(f"не удалось вычислить дату для '{schedule}'")

    if kind == "once":
        match = re.fullmatch(r"(\d{4}-\d{2}-\d{2}):(\d{1,2}):(\d{2})", rest.strip())
        if not match:
            raise ScheduleError(
                f"неверное расписание '{schedule}': ожидается once:ГГГГ-ММ-ДД:ЧЧ:ММ"
            )
        date_part, hours_part, minutes_part = match.groups()
        try:
            candidate = datetime.strptime(date_part, "%Y-%m-%d")
        except ValueError as exc:
            raise ScheduleError(
                f"неверная дата '{date_part}' в расписании '{schedule}'"
            ) from exc
        hours, minutes = _parse_time(hours_part + ":" + minutes_part)
        return candidate.replace(hour=hours, minute=minutes)

    if kind == "interval":
        match = re.fullmatch(r"(\d+)\s*([smhd])", rest.strip().lower())
        if not match:
            raise ScheduleError(
                f"неверное расписание '{schedule}': ожидается interval:N{{s|m|h|d}}, "
                "например interval:30s или interval:2h"
            )
        amount = int(match.group(1))
        if amount <= 0:
            raise ScheduleError("интервал должен быть положительным числом")
        unit = match.group(2)
        return now + INTERVAL_UNITS[unit][1] * amount

    raise ScheduleError(
        f"неизвестный тип расписания '{kind}': поддерживаются daily, weekly, "
        "monthly, once, interval"
    )


def describe_schedule(schedule: str) -> str:
    """Возвращает человекочитаемое описание расписания."""
    schedule = (schedule or "").strip()
    kind, _, rest = schedule.partition(":")
    kind = kind.lower()
    try:
        if kind == "daily":
            hours, minutes = _parse_time(rest)
            return f"ежедневно в {hours:02d}:{minutes:02d}"
        if kind == "weekly":
            parts = rest.split(":")
            day = parts[0].lower()
            hours, minutes = _parse_time(parts[1] + ":" + parts[2])
            return (
                f"еженедельно ({WEEKDAYS_RU.get(day, day)}) "
                f"в {hours:02d}:{minutes:02d}"
            )
        if kind == "monthly":
            parts = rest.split(":")
            day = int(parts[0])
            hours, minutes = _parse_time(parts[1] + ":" + parts[2])
            return f"ежемесячно, {day}-го числа в {hours:02d}:{minutes:02d}"
        if kind == "once":
            match = re.fullmatch(r"(\d{4}-\d{2}-\d{2}):(\d{1,2}):(\d{2})", rest.strip())
            if match:
                date_part, hours_part, minutes_part = match.groups()
                hours, minutes = _parse_time(hours_part + ":" + minutes_part)
                return f"однократно {date_part} в {hours:02d}:{minutes:02d}"
        if kind == "interval":
            match = re.fullmatch(r"(\d+)\s*([smhd])", rest.strip().lower())
            if match:
                amount = int(match.group(1))
                unit = match.group(2)
                return f"каждые {amount} {INTERVAL_UNITS[unit][0]}"
    except (ScheduleError, ValueError, IndexError):
        pass
    return schedule


@dataclass
class Task:
    """Описание задачи шедулера."""

    id: int
    operation: str
    source: str
    schedule: str
    destination: Optional[str] = None
    enabled: bool = True
    created_at: str = field(
        default_factory=lambda: datetime.now().isoformat(timespec="seconds")
    )
    last_run: Optional[str] = None
    next_run: Optional[str] = None

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> "Task":
        return cls(
            id=int(data["id"]),
            operation=str(data["operation"]),
            source=str(data["source"]),
            destination=data.get("destination"),
            schedule=str(data["schedule"]),
            enabled=bool(data.get("enabled", True)),
            created_at=str(data.get("created_at", "")),
            last_run=data.get("last_run"),
            next_run=data.get("next_run"),
        )

    @property
    def operation_ru(self) -> str:
        return OPERATIONS_RU.get(self.operation, self.operation)

    def __str__(self) -> str:
        return (
            f"#{self.id} | {self.operation} | {self.schedule} | "
            f"источник: {self.source} | назначение: {self.destination or '-'}"
        )
