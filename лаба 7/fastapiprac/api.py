from fastapi import FastAPI, HTTPException
import uvicorn

from config import DBSettings
from models import Author, Book
from response_models import AuthorCreate, AuthorRead, BookCreate, BookRead

app = FastAPI(
    title="FastAPIPractice",
    description="API книжного каталога на FastAPI + SQLAlchemy + Alembic",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)


def book_to_read(book: Book) -> BookRead:
    return BookRead(
        id=book.id,
        title=book.title,
        author_id=book.author_id,
        year=book.year,
        genre=book.genre,
        price=book.price,
        in_stock=book.in_stock,
    )


def author_to_read(author: Author) -> AuthorRead:
    return AuthorRead(id=author.id, name=author.name)


@app.get("/authors/select", response_model=list[AuthorRead])
async def get_authors():
    with DBSettings.get_session() as conn:
        authors = conn.query(Author).all()
        return [author_to_read(author) for author in authors]


@app.post("/authors/add", response_model=AuthorRead)
async def add_author(author: AuthorCreate):
    with DBSettings.get_session() as conn:
        existing = conn.query(Author).filter(Author.name == author.name).first()
        if existing is not None:
            raise HTTPException(status_code=400, detail="Автор уже существует")

        new_author = Author(name=author.name)
        conn.add(new_author)
        conn.commit()
        conn.refresh(new_author)
        return author_to_read(new_author)


@app.get("/books/select", response_model=list[BookRead])
async def get_books():
    with DBSettings.get_session() as conn:
        books = conn.query(Book).all()
        return [book_to_read(book) for book in books]


@app.get("/books/select/{book_id}", response_model=BookRead)
async def get_book(book_id: int):
    with DBSettings.get_session() as conn:
        book = conn.query(Book).filter(Book.id == book_id).first()
        if book is None:
            raise HTTPException(status_code=404, detail="Книга не найдена")
        return book_to_read(book)


@app.post("/books/add", response_model=BookRead)
async def add_book(book: BookCreate):
    with DBSettings.get_session() as conn:
        author = conn.query(Author).filter(Author.name == book.author).first()
        if author is None:
            raise HTTPException(status_code=404, detail="Автор не найден")

        new_book = Book(
            title=book.title,
            author_id=author.id,
            year=book.year,
            genre=book.genre,
            price=book.price,
            in_stock=book.in_stock,
        )
        conn.add(new_book)
        conn.commit()
        conn.refresh(new_book)
        return book_to_read(new_book)


@app.put("/books/update/{book_id}", response_model=BookRead)
async def update_book(book_id: int, book: BookCreate):
    with DBSettings.get_session() as conn:
        existing_book = conn.query(Book).filter(Book.id == book_id).first()
        if existing_book is None:
            raise HTTPException(status_code=404, detail="Книга не найдена")

        author = conn.query(Author).filter(Author.name == book.author).first()
        if author is None:
            raise HTTPException(status_code=404, detail="Автор не найден")

        existing_book.title = book.title
        existing_book.author_id = author.id
        existing_book.year = book.year
        existing_book.genre = book.genre
        existing_book.price = book.price
        existing_book.in_stock = book.in_stock

        conn.commit()
        conn.refresh(existing_book)
        return book_to_read(existing_book)


@app.delete("/books/delete/{book_id}")
async def delete_book(book_id: int):
    with DBSettings.get_session() as conn:
        book = conn.query(Book).filter(Book.id == book_id).first()
        if book is None:
            raise HTTPException(status_code=404, detail="Книга не найдена")

        conn.delete(book)
        conn.commit()
        return {"message": "Книга удалена"}


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)
