# FastAPI Users — практическая работа № 8

API управления пользователями и ролями на **FastAPI + SQLAlchemy ORM + Alembic + PostgreSQL**.
Выполнено по методическим указаниям «FastAPI + ORM», раздел 9 «Самостоятельное задание»:
реализованы получение, добавление, **обновление (PUT)** и **удаление (DELETE)** пользователей.

## Состав проекта

| Файл | Назначение |
|---|---|
| `models.py` | ORM-модели `User` (таблица `users`) и `Role` (таблица `roles`), связь «один ко многим» через `role_id` — `roles.id` |
| `config.py` | строка подключения к PostgreSQL и класс `DBSettings` с методом `get_session()` |
| `response_models.py` | Pydantic-модели `UserCreate`, `UserRead`, `RoleCreate`, `RoleRead` |
| `api.py` | приложение FastAPI и четыре эндпоинта для работы с пользователями |
| `alembic.ini`, `alembic/` | настройки и миграция Alembic: создание таблиц `roles`, `users` и начальных ролей |
| `pyproject.toml`, `uv.lock` | зависимости проекта (управление через `uv`) |

## Требования

- Python 3.10+ (проверено на Python 3.14);
- PostgreSQL (проверено на PostgreSQL 18);
- инструмент `uv` (или любой другой менеджер пакетов).

## База данных

Используется отдельная база `fastapi_users` на локальном PostgreSQL:

```
postgresql+psycopg2://postgres:123@localhost:5432/fastapi_users
```

Строка подключения прописана в `config.py` и `alembic.ini`. Для приложения её можно
переопределить переменной окружения `DATABASE_URL`.

Создание базы (если её ещё нет):

```sql
CREATE DATABASE fastapi_users;
```

## Запуск

Команды выполняются из папки проекта `fastapi_users`:

```powershell
# 1. Установить зависимости и создать виртуальное окружение
uv sync

# 2. Применить миграции Alembic (создаст таблицы roles, users и роли: пользователь, админ, помощник)
uv run alembic upgrade head

# 3. Запустить приложение
uv run python api.py
# или:
uv run uvicorn api:app --host 127.0.0.1 --port 8000
```

После запуска сервер доступен по адресу `http://127.0.0.1:8000`,
документация Swagger UI — `http://127.0.0.1:8000/docs`,
ReDoc — `http://127.0.0.1:8000/redoc`.

## Эндпоинты API

| Метод | Конечная точка | Параметры | Назначение |
|---|---|---|---|
| `GET` | `/users/select/{user_id}` | `user_id` — путь | получить пользователя по id: `{"id", "name", "role_id"}` |
| `POST` | `/users/add` | `user_name`, `user_role` — query | добавить пользователя с ролью; ответ: `{"name", "role"}` |
| `PUT` | `/users/update/{user_id}` | `user_id` — путь; `user_name`, `user_role` — query | изменить имя и роль пользователя; ответ: `{"id", "name", "role_id"}` |
| `DELETE` | `/users/delete/{user_id}` | `user_id` — путь | удалить пользователя; ответ: `{"message": "Пользователь удалён"}` |

Начальные роли в таблице `roles`:

| id | name |
|---|---|
| 1 | пользователь |
| 2 | админ |
| 3 | помощник |

Обработка ошибок:

- `404` «Пользователь не найден» — если пользователя с указанным `user_id` нет (GET, PUT, DELETE);
- `404` «Роль не найдена» — если при добавлении или обновлении указана роль, которой нет в таблице `roles`.

## Примеры запросов

Примеры для PowerShell (`Invoke-RestMethod`) и браузера Swagger:

```
POST   http://127.0.0.1:8000/users/add?user_name=Иван&user_role=админ
GET    http://127.0.0.1:8000/users/select/1
PUT    http://127.0.0.1:8000/users/update/1?user_name=Иван%20Петров&user_role=помощник
DELETE http://127.0.0.1:8000/users/delete/1
```

В Swagger UI (`/docs`) параметры `user_name`, `user_role` вводятся в соответствующие поля формы,
кириллица и пробелы кодируются автоматически.

## Результаты проверки

Фактический протокол всех запросов (добавление, получение, обновление, удаление,
ошибочные ситуации и итоговое состояние таблицы `users`) находится в файле
`../тестирование.txt`.
