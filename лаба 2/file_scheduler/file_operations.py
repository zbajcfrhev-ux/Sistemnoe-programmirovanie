# -*- coding: utf-8 -*-
"""Операции с файлами: копирование, перемещение, удаление, архивирование."""

from __future__ import annotations

import shutil
import zipfile
from pathlib import Path
from typing import Optional


class FileOperationError(Exception):
    """Ошибка выполнения файловой операции."""


class FileOperations:
    """Набор операций с файлами и каталогами для задач шедулера."""

    @staticmethod
    def _resolve_destination(source: Path, destination: str | Path) -> Path:
        """Определяет итоговый путь назначения.

        Каталогом считается существующий каталог, путь с разделителем в конце
        или несуществующий путь без расширения (например, backup). В этом случае
        объект помещается внутрь каталога с исходным именем. Иначе назначение
        рассматривается как полный путь к файлу или каталогу.
        """
        destination_str = str(destination)
        dest = Path(destination)
        if (
            dest.is_dir()
            or destination_str.endswith(("/", "\\"))
            or (not dest.exists() and dest.suffix == "")
        ):
            return dest / source.name
        return dest

    @staticmethod
    def copy(source: str | Path, destination: str | Path) -> Path:
        """Копирует файл или каталог source в destination."""
        src = Path(source)
        if not src.exists():
            raise FileOperationError(f"источник не найден: {src}")
        dst = FileOperations._resolve_destination(src, destination)
        try:
            dst.parent.mkdir(parents=True, exist_ok=True)
            if src.is_dir():
                shutil.copytree(src, dst, dirs_exist_ok=True)
            else:
                shutil.copy2(src, dst)
        except OSError as exc:
            raise FileOperationError(
                f"не удалось скопировать '{src}': {exc}"
            ) from exc
        return dst

    @staticmethod
    def move(source: str | Path, destination: str | Path) -> Path:
        """Перемещает файл или каталог source в destination."""
        src = Path(source)
        if not src.exists():
            raise FileOperationError(f"источник не найден: {src}")
        dst = FileOperations._resolve_destination(src, destination)
        try:
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(src), str(dst))
        except OSError as exc:
            raise FileOperationError(
                f"не удалось переместить '{src}': {exc}"
            ) from exc
        return dst

    @staticmethod
    def delete(source: str | Path) -> Path:
        """Удаляет файл или каталог source."""
        src = Path(source)
        if not src.exists():
            raise FileOperationError(f"источник не найден: {src}")
        try:
            if src.is_dir():
                shutil.rmtree(src)
            else:
                src.unlink()
        except OSError as exc:
            raise FileOperationError(
                f"не удалось удалить '{src}': {exc}"
            ) from exc
        return src

    @staticmethod
    def _archive_path(source: Path, destination: Optional[str | Path]) -> Path:
        """Определяет имя итогового zip-архива."""
        if destination is None:
            return source.parent / (source.name + ".zip")
        dest_str = str(destination)
        dest = Path(destination)
        if (
            dest.is_dir()
            or dest_str.endswith(("/", "\\"))
            or (not dest.exists() and dest.suffix == "")
        ):
            return dest / (source.name + ".zip")
        if dest.suffix.lower() != ".zip":
            return dest.with_name(dest.name + ".zip")
        return dest

    @staticmethod
    def archive(
        source: str | Path, destination: Optional[str | Path] = None
    ) -> Path:
        """Создаёт zip-архив из файла или каталога source.

        Если destination не указан, архив создаётся рядом с источником
        с именем <имя источника>.zip. Исходный объект не удаляется.
        """
        src = Path(source)
        if not src.exists():
            raise FileOperationError(f"источник не найден: {src}")
        archive_path = FileOperations._archive_path(src, destination)
        try:
            archive_path.parent.mkdir(parents=True, exist_ok=True)
            with zipfile.ZipFile(
                archive_path, "w", compression=zipfile.ZIP_DEFLATED
            ) as zip_file:
                if src.is_dir():
                    files = [p for p in src.rglob("*") if p.is_file()]
                    if not files:
                        # Пустой каталог тоже сохраняем в архиве
                        zip_file.writestr(f"{src.name}/", "")
                    for file_path in files:
                        arcname = Path(src.name) / file_path.relative_to(src)
                        zip_file.write(file_path, arcname=str(arcname))
                else:
                    zip_file.write(src, arcname=src.name)
        except OSError as exc:
            raise FileOperationError(
                f"не удалось создать архив '{archive_path}': {exc}"
            ) from exc
        return archive_path
