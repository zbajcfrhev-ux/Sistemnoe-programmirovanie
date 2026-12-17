import os

from sqlalchemy import create_engine
from sqlalchemy.orm import Session

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+psycopg2://postgres:123@localhost:5432/fastapi_users",
)

engine = create_engine(DATABASE_URL)


class DBSettings:
    @staticmethod
    def get_session():
        return Session(bind=engine)
