from collections.abc import Iterator
from datetime import date, timedelta
from decorators import confirm_operation
from models import Book, Loan
from storage import Storage


class LendingError(ValueError):
    """Ошибка в операциях библиотеки."""


class Library:
    def __init__(self, storage: Storage) -> None:
        self.storage = storage
        self.books, self.readers, self.loans = storage.load()

    def add_book(self, code: str, title: str, author: str) -> None:
        if code in self.books:
            raise LendingError("Этот код книги уже занят.")
        if not code or not title or not author:
            raise LendingError("Заполните все поля книги.")
        self.books[code] = Book(code, title, author)

    def search(self, query: str = "") -> list[Book]:
        needle = query.strip().casefold()
        return [
            book for book in self.books.values()
            if needle in book.title.casefold() or needle in book.author.casefold()
        ]

    def active_loans(self) -> list[Loan]:
        return [loan for loan in self.loans if loan.active]

    @confirm_operation
    def issue(self, book_code: str, reader_card: str, today: date) -> Loan:
        if book_code not in self.books or reader_card not in self.readers:
            raise LendingError("Нет книги или читателя с таким кодом.")
        active = self.active_loans()
        if any(loan.book_code == book_code for loan in active):
            raise LendingError("Книга уже выдана.")
        if sum(loan.reader_card == reader_card for loan in active) >= 3:
            raise LendingError("У читателя уже три книги на руках.")
        loan = Loan(book_code, reader_card, today, today + timedelta(days=14))
        self.loans.append(loan)
        return loan

    @confirm_operation
    def receive(self, book_code: str, today: date) -> Loan:
        for loan in self.active_loans():
            if loan.book_code == book_code:
                loan.returned_on = today
                return loan
        raise LendingError("Активная выдача не найдена.")

    def overdue(self, today: date) -> Iterator[Loan]:
        for loan in self.active_loans():
            if loan.due_on < today:
                yield loan

    def save(self) -> None:
        self.storage.save(self.books, self.readers, self.loans)
