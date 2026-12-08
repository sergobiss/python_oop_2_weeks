"""Сервисный слой библиотеки: бизнес-правила, операции и декоратор логирования."""
from collections.abc import Callable, Iterator
from datetime import date, datetime, timedelta
from functools import wraps
import logging
from typing import Any

from exceptions import (
    BookNotAvailableError,
    BookNotFoundError,
    DuplicateBookError,
    DuplicateReaderError,
    LoanNotFoundError,
    ReaderLimitError,
    ReaderNotFoundError,
    ValidationError,
)
from models import Book, Loan, Reader
from storage import Storage

logger = logging.getLogger("library")


def log_operation(func: Callable[..., Any]) -> Callable[..., Any]:
    """Декоратор: записывает успешные операции и ошибки в журнал библиотеки."""

    @wraps(func)
    def wrapper(self: "Library", *args: Any, **kwargs: Any) -> Any:
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        try:
            result = func(self, *args, **kwargs)
        except Exception as error:
            entry = f"[{timestamp}] ERROR {func.__name__}: {error}"
            self.operation_log.append(entry)
            logger.warning(entry)
            raise
        entry = f"[{timestamp}] OK {func.__name__}: {result}"
        self.operation_log.append(entry)
        logger.info(entry)
        return result

    return wrapper


class Library:
    """Основной сервис управления каталогом, читателями и выдачами."""

    MAX_BOOKS_PER_READER = 3
    DEFAULT_LOAN_DAYS = 14

    def __init__(self, storage: Storage) -> None:
        self.storage = storage
        self.books, self.readers, self.loans = storage.load()
        self.operation_log: list[str] = []

    def save(self) -> None:
        """Сохраняет текущее состояние в подключённое хранилище."""
        self.storage.save(self.books, self.readers, self.loans)

    # --- Книги ---

    @log_operation
    def add_book(self, code: str, title: str, author: str) -> Book:
        code = code.strip().lower()
        title = title.strip()
        author = author.strip()
        if not code or not title or not author:
            raise ValidationError("Код, название и автор книги должны быть заполнены.")
        if code in self.books:
            raise DuplicateBookError(f"Книга с кодом '{code}' уже есть в каталоге.")
        book = Book(code=code, title=title, author=author)
        self.books[code] = book
        return book

    @log_operation
    def remove_book(self, code: str) -> Book:
        code = code.strip().lower()
        if code not in self.books:
            raise BookNotFoundError(f"Книга с кодом '{code}' не найдена.")
        if self.is_book_on_loan(code):
            raise BookNotAvailableError(
                f"Нельзя удалить книгу '{code}': она сейчас выдана читателю."
            )
        return self.books.pop(code)

    def is_book_on_loan(self, book_code: str) -> bool:
        return any(loan.book_code == book_code for loan in self.active_loans())

    def list_books(self, only_available: bool = False) -> list[Book]:
        books = list(self.books.values())
        if only_available:
            busy_codes = {loan.book_code for loan in self.active_loans()}
            books = [book for book in books if book.code not in busy_codes]
        return books

    def search_books(self, query: str = "", only_available: bool = False) -> list[Book]:
        needle = query.strip().casefold()
        candidates = self.list_books(only_available=only_available)
        if not needle:
            return candidates
        return [
            book
            for book in candidates
            if needle in book.title.casefold() or needle in book.author.casefold()
        ]

    # --- Читатели ---

    @log_operation
    def register_reader(self, card: str, name: str) -> Reader:
        card = card.strip().lower()
        name = name.strip()
        if not card or not name:
            raise ValidationError("Номер билета и имя читателя должны быть заполнены.")
        if card in self.readers:
            raise DuplicateReaderError(f"Читатель с билетом '{card}' уже зарегистрирован.")
        reader = Reader(card=card, name=name)
        self.readers[card] = reader
        return reader

    def list_readers(self) -> list[Reader]:
        return list(self.readers.values())

    # --- Выдачи и возвраты ---

    def active_loans(self) -> list[Loan]:
        return [loan for loan in self.loans if loan.active]

    def reader_active_loans(self, reader_card: str) -> list[Loan]:
        card = reader_card.strip().lower()
        return [loan for loan in self.active_loans() if loan.reader_card == card]

    @log_operation
    def issue_book(
        self,
        book_code: str,
        reader_card: str,
        today: date | None = None,
        loan_days: int = DEFAULT_LOAN_DAYS,
    ) -> Loan:
        book_code = book_code.strip().lower()
        reader_card = reader_card.strip().lower()
        today = today or date.today()

        if loan_days <= 0:
            raise ValidationError("Срок выдачи должен быть положительным числом дней.")
        if book_code not in self.books:
            raise BookNotFoundError(f"Книга с кодом '{book_code}' не найдена.")
        if reader_card not in self.readers:
            raise ReaderNotFoundError(f"Читатель с билетом '{reader_card}' не найден.")

        active = self.active_loans()
        if any(loan.book_code == book_code for loan in active):
            raise BookNotAvailableError(f"Книга '{book_code}' уже выдана.")
        if sum(loan.reader_card == reader_card for loan in active) >= self.MAX_BOOKS_PER_READER:
            raise ReaderLimitError(
                f"У читателя '{reader_card}' уже максимум книг на руках "
                f"({self.MAX_BOOKS_PER_READER})."
            )

        loan = Loan(
            book_code=book_code,
            reader_card=reader_card,
            issued_on=today,
            due_on=today + timedelta(days=loan_days),
        )
        self.loans.append(loan)
        return loan

    @log_operation
    def return_book(self, book_code: str, today: date | None = None) -> Loan:
        book_code = book_code.strip().lower()
        today = today or date.today()

        if book_code not in self.books:
            raise BookNotFoundError(f"Книга с кодом '{book_code}' не найдена.")

        for loan in self.active_loans():
            if loan.book_code == book_code:
                loan.returned_on = today
                return loan
        raise LoanNotFoundError(f"Активная выдача для книги '{book_code}' не найдена.")

    def overdue_loans(self, today: date | None = None) -> Iterator[Loan]:
        check_date = today or date.today()
        for loan in self.active_loans():
            if loan.is_overdue(check_date):
                yield loan
