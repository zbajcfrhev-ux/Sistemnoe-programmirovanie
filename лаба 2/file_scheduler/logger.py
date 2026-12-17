# -*- coding: utf-8 -*-
"""Журналирование выполненных задач шедулера."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Optional


class Logger:
    """Записывает результаты выполнения задач в текстовый журнал."""

    def __init__(self, log_file: str | Path):
        self.log_file = Path(log_file)
        self.log_file.parent.mkdir(parents=True, exist_ok=True)

    def log(self, task, status: str, message: str = "") -> str:
        """Добавляет запись о задаче: дата, время, операция, источник, статус."""
        now = datetime.now()
        line = (
            f"{now:%Y-%m-%d %H:%M:%S} | Задача #{task.id} | {task.operation} | "
            f"источник: {task.source} | "
            f"назначение: {task.destination or '-'} | "
            f"статус: {status} | {message}"
        ).rstrip(" |")
        with self.log_file.open("a", encoding="utf-8") as file:
            file.write(line + "\n")
        return line

    def read(self, limit: Optional[int] = 20) -> list[str]:
        """Возвращает последние limit строк журнала (или все, если limit=None)."""
        if not self.log_file.exists():
            return []
        lines = self.log_file.read_text(encoding="utf-8").splitlines()
        if limit is None or limit <= 0:
            return lines
        return lines[-limit:]
