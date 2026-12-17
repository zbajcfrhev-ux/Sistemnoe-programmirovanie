from fastapi import FastAPI, HTTPException
import uvicorn

from config import DBSettings
from models import Role, User
from response_models import RoleCreate, RoleRead, UserCreate, UserRead

app = FastAPI(
    title="FastAPI Users",
    description="pracAPI — управление пользователями и ролями (FastAPI + SQLAlchemy + Alembic)",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)


def user_to_read(user: User) -> UserRead:
    return UserRead(id=user.id, name=user.name, role_id=user.role_id)


@app.get("/users/select/{user_id}", response_model=UserRead)
async def get_users(user_id: int):
    with DBSettings.get_session() as conn:
        user = conn.query(User).filter(User.id == user_id).first()
        if user is None:
            raise HTTPException(status_code=404, detail="Пользователь не найден")
        return user_to_read(user)


@app.post("/users/add", response_model=UserCreate)
async def add_users(user_name: str, user_role: str):
    user = UserCreate(name=user_name, role=user_role)
    with DBSettings.get_session() as conn:
        role_db = conn.query(Role).filter(Role.name == user.role).first()
        if role_db is None:
            raise HTTPException(status_code=404, detail="Роль не найдена")

        new_user = User(name=user.name, role_id=role_db.id)
        conn.add(new_user)
        conn.commit()
        return user


@app.put("/users/update/{user_id}", response_model=UserRead)
async def update_user(user_id: int, user_name: str, user_role: str):
    with DBSettings.get_session() as conn:
        user = conn.query(User).filter(User.id == user_id).first()
        if user is None:
            raise HTTPException(status_code=404, detail="Пользователь не найден")

        role_db = conn.query(Role).filter(Role.name == user_role).first()
        if role_db is None:
            raise HTTPException(status_code=404, detail="Роль не найдена")

        user.name = user_name
        user.role_id = role_db.id
        conn.commit()
        conn.refresh(user)
        return user_to_read(user)


@app.delete("/users/delete/{user_id}")
async def delete_user(user_id: int):
    with DBSettings.get_session() as conn:
        user = conn.query(User).filter(User.id == user_id).first()
        if user is None:
            raise HTTPException(status_code=404, detail="Пользователь не найден")

        conn.delete(user)
        conn.commit()
        return {"message": "Пользователь удалён"}


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)
