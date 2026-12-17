# Системное программирование

**Учебная дисциплина:** МДК.01.04 Системное программирование  
**Специальность:** 09.02.07 Информационные системы и программирование  
**Выполнила:** Чепурина А.Г., группа ПР-25.106

В репозитории собраны практические и лабораторные работы по дисциплине
«Системное программирование» (язык Python).

## Состав репозитория

| Папка | Работа | Содержимое |
|---|---|---|
| [`лаба 1`](https://github.com/zbajcfrhev-ux/Sistemnoe-programmirovanie/tree/main/%D0%BB%D0%B0%D0%B1%D0%B0%201) | Практическая работа № 1. Обработка исключений (вариант 18) | `task1.py`–`task3.py`, отчёт PDF, протокол тестирования |
| [`лаба 2`](https://github.com/zbajcfrhev-ux/Sistemnoe-programmirovanie/tree/main/%D0%BB%D0%B0%D0%B1%D0%B0%202) | Практическая работа № 2. Разработка файлового шедулера | `file_scheduler/`, `tests/`, `README.md`, отчёт DOCX/PDF, протокол тестирования, демонстрационные файлы |
| [`лаба 3`](https://github.com/zbajcfrhev-ux/Sistemnoe-programmirovanie/tree/main/%D0%BB%D0%B0%D0%B1%D0%B0%203) | Лабораторная работа № 3. Условный оператор if (вариант 3 — № 18 по кругу) | `task1.py`–`task3.py`, блок-схемы, рисунок области, отчёт DOCX/PDF, протокол тестирования |
| [`лаба 4`](https://github.com/zbajcfrhev-ux/Sistemnoe-programmirovanie/tree/main/%D0%BB%D0%B0%D0%B1%D0%B0%204) | Лабораторная работа № 4. Циклы в языке Python (вариант 1) | `task1.py`–`task4.py`, отчёт DOCX/PDF |
| [`лаба 5`](https://github.com/zbajcfrhev-ux/Sistemnoe-programmirovanie/tree/main/%D0%BB%D0%B0%D0%B1%D0%B0%205) | Лабораторная работа № 5. Списки в языке Python (вариант 1) | `task1.py`–`task4.py`, отчёт DOCX/PDF, протокол тестирования |
| [`лаба 7`](https://github.com/zbajcfrhev-ux/Sistemnoe-programmirovanie/tree/main/%D0%BB%D0%B0%D0%B1%D0%B0%207) | Лабораторная работа № 7. API книжного каталога на FastAPI + SQLAlchemy + Alembic | проект `fastapiprac` |

## Ссылки на отдельные работы

Каждую работу можно открыть и отправить преподавателю по отдельной ссылке:

- лаба 1 — Практическая работа № 1 «Обработка исключений»:  
  https://github.com/zbajcfrhev-ux/Sistemnoe-programmirovanie/tree/main/%D0%BB%D0%B0%D0%B1%D0%B0%201
- лаба 2 — Практическая работа № 2 «Разработка файлового шедулера»:  
  https://github.com/zbajcfrhev-ux/Sistemnoe-programmirovanie/tree/main/%D0%BB%D0%B0%D0%B1%D0%B0%202
- лаба 3 — Лабораторная работа № 3 «Условный оператор if»:  
  https://github.com/zbajcfrhev-ux/Sistemnoe-programmirovanie/tree/main/%D0%BB%D0%B0%D0%B1%D0%B0%203
- лаба 4 — Лабораторная работа № 4 «Циклы в языке Python»:  
  https://github.com/zbajcfrhev-ux/Sistemnoe-programmirovanie/tree/main/%D0%BB%D0%B0%D0%B1%D0%B0%204
- лаба 5 — Лабораторная работа № 5 «Списки в языке Python»:  
  https://github.com/zbajcfrhev-ux/Sistemnoe-programmirovanie/tree/main/%D0%BB%D0%B0%D0%B1%D0%B0%205
- лаба 7 — Лабораторная работа № 7 «FastAPI + ORM»:  
  https://github.com/zbajcfrhev-ux/Sistemnoe-programmirovanie/tree/main/%D0%BB%D0%B0%D0%B1%D0%B0%207

Общая ссылка на репозиторий:  
https://github.com/zbajcfrhev-ux/Sistemnoe-programmirovanie

## Примечания

- Виртуальные окружения (`.venv/`) и кэш Python (`__pycache__/`) в репозиторий не включены — они перечислены в `.gitignore`.
- Программы лабораторных работ 1–5 используют только стандартную библиотеку Python 3.10+ и запускаются из соответствующей папки командой `python taskN.py`.
- Проект лабораторной работы 7 (`лаба 7/fastapiprac`) требует установки зависимостей через `uv sync` и настроенного подключения к PostgreSQL (см. `config.py`).
