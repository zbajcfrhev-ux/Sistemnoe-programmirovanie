# Файловый шедулер (практическая работа № 2)

Консольное приложение на Python для планирования и выполнения операций с файлами
по расписанию: копирование, перемещение, удаление и архивирование.

## Состав проекта

| Файл | Назначение |
|---|---|
| `file_scheduler/task.py` | класс `Task`, разбор расписания (`compute_next_run`, `describe_schedule`) |
| `file_scheduler/file_operations.py` | класс `FileOperations`: `copy`, `move`, `delete`, `archive` |
| `file_scheduler/logger.py` | класс `Logger`: журнал выполненных задач |
| `file_scheduler/scheduler.py` | класс `Scheduler`: хранение задач, расписание, выполнение |
| `file_scheduler/main.py` | консольный интерфейс (argparse) |
| `tests/test_scheduler.py` | модульные тесты (`unittest`) |
| `tasks.json` | файл сохранённых задач (создаётся автоматически) |
| `scheduler.log` | журнал выполнения задач (создаётся автоматически) |

## Форматы расписания

| Формат | Значение |
|---|---|
| `daily:ЧЧ:ММ` | ежедневно в указанное время, например `daily:10:00` |
| `weekly:day:ЧЧ:ММ` | еженедельно (`day`: `mon`, `tue`, `wed`, `thu`, `fri`, `sat`, `sun`) |
| `monthly:ДД:ЧЧ:ММ` | ежемесячно в указанный день месяца |
| `once:ГГГГ-ММ-ДД:ЧЧ:ММ` | однократно в указанные дату и время |
| `interval:N{s\|m\|h\|d}` | каждые N секунд/минут/часов/дней (например, `interval:30s`) |

## Команды консольного интерфейса

Запуск из каталога `Практическая работа 2`:

```bash
python -m file_scheduler.main add -o copy -s "путь\к\файлу" -d "путь\к\назначению" -t "daily:10:00"
python -m file_scheduler.main view
python -m file_scheduler.main delete --id 1
python -m file_scheduler.main run --id 1
python -m file_scheduler.main run-pending
python -m file_scheduler.main start
python -m file_scheduler.main logs
```

Описание команд:

- `add` — добавить задачу (операция `copy`, `move`, `delete`, `archive`; источник; назначение для `copy`/`move`; расписание);
- `view` — показать список задач с расписанием и временем следующего выполнения;
- `delete --id N` — удалить задачу по номеру;
- `run --id N` — выполнить задачу немедленно;
- `run-pending` — выполнить все задачи, время которых наступило;
- `start` — запустить цикл шедулера (проверка задач каждые `--poll` секунд, остановка — `Ctrl+C`);
- `logs` — показать последние записи журнала (`-n N` — количество строк).

## Тестирование

```bash
python -m unittest discover -s tests -v
```

Только стандартная библиотека Python 3.10+ (внешние зависимости не требуются).
