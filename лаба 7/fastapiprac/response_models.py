from pydantic import BaseModel


class AuthorCreate(BaseModel):
    name: str


class AuthorRead(BaseModel):
    id: int
    name: str


class BookCreate(BaseModel):
    title: str
    author: str
    year: int
    genre: str
    price: float
    in_stock: bool = True


class BookRead(BaseModel):
    id: int
    title: str
    author_id: int
    year: int
    genre: str
    price: float
    in_stock: bool
