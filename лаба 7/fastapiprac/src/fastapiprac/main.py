import json
import os
from pathlib import Path

import uvicorn
from fastapi import FastAPI
from pydantic import BaseModel

DATA_FILE = Path(__file__).resolve().parent / "data.json"

#запускаем приложение
app = FastAPI(
    title="FastAPIPractice",
    description="First FastAPI application",
    docs_url="/docs",
    redoc_url="/redoc"
)

#читаем данные
with open(DATA_FILE, "r", encoding="utf-8") as f:
    data = json.load(f)

class Book(BaseModel):
    id: int
    title: str
    author: str
    year: int
    genre: str
    price: float
    in_stock: bool

def save_data():
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

@app.get("/books", response_model=list[Book])
async def get_books():
    return data["books"]

@app.get("/books/{book_id}", response_model=Book)
async def get_book(book_id: int):
    for book in data["books"]:
        if book["id"] == book_id:
            return book
    return None

@app.post("/books") #добавляем новую
async def add_book(book: Book):
    data["books"].append(book.model_dump())
    save_data()
    return book

@app.delete("/books/{book_id}")
async def delete_book(book_id: int):
    for book in data["books"]:
        if book["id"] == book_id:
            data["books"].remove(book)
            save_data()
            return {"message": "Книга удалена"}
    return {"message": "Книга не найдена"}

@app.put("/books/{book_id}") #обновление по id
async def update_book(book_id: int, updated_book: Book):
    for i, book in enumerate(data["books"]):
        if book["id"] == book_id:
            data["books"][i] = updated_book.model_dump()
            save_data()
            return updated_book
    return {"message": "Книга не найдена"}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)