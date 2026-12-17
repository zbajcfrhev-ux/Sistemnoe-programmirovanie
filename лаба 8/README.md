# Лабораторная/практическая работа № 8 — FastAPI + ORM (пользователи и роли)

Самостоятельное задание по методическим указаниям «FastAPI + ORM»: реализовать
обновление (`PUT`) и удаление (`DELETE`) данных в базе данных для API пользователей и ролей.

## Состав папки

| Путь | Описание |
|---|---|
| `fastapi_users/` | проект FastAPI + SQLAlchemy + Alembic (подробное описание — в `fastapi_users/README.md`) |
| `тестирование.txt` | фактический протокол проверки всех запросов API и состояния БД |

## Что реализовано

- модели `User` и `Role` (таблицы `users` и `roles`, внешний ключ `role_id → roles.id`);
- миграция Alembic, создающая таблицы и три роли: `пользователь`, `админ`, `помощник`;
- API (Swagger `/docs`):
  - `GET /users/select/{user_id}` — получение пользователя по id;
  - `POST /users/add` — добавление пользователя (`user_name`, `user_role`);
  - `PUT /users/update/{user_id}` — обновление имени и роли пользователя;
  - `DELETE /users/delete/{user_id}` — удаление пользователя;
- обработка ошибок: `404` для несуществующего пользователя или роли.

## Быстрый запуск

Из папки `fastapi_users`:

```powershell
uv sync
uv run alembic upgrade head
uv run python api.py
```

База данных: PostgreSQL, `fastapi_users`, строка подключения
`postgresql+psycopg2://postgres:123@localhost:5432/fastapi_users`.
После запуска Swagger доступен по адресу `http://127.0.0.1:8000/docs`.
