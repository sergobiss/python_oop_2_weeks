"""Модели предметной области библиотеки (dataclasses)."""
from dataclasses import dataclass
from datetime import date


@dataclass
class Book:
    code: str
    title: str
    author: str

    def __str__(self) -> str:
        return f"[{self.code}] {self.title} — {self.author}"


@dataclass
class Reader:
    card: str
    name: str

    def __str__(self) -> str:
        return f"[{self.card}] {self.name}"


@dataclass
class Loan:
    book_code: str
    reader_card: str
    issued_on: date
    due_on: date
    returned_on: date | None = None

    @property
    def active(self) -> bool:
        """Возвращает True, если книга ещё на руках у читателя."""
        return self.returned_on is None

    def is_overdue(self, today: date) -> bool:
        """Возвращает True, если выдача активна и срок возврата прошёл."""
        return self.active and self.due_on < today

    def __str__(self) -> str:
        status = (
            f"возвращена {self.returned_on.isoformat()}"
            if self.returned_on is not None
            else f"до {self.due_on.isoformat()}"
        )
        return f"{self.book_code} -> читатель {self.reader_card} ({status})"
