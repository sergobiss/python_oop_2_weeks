from dataclasses import dataclass
from datetime import date


@dataclass
class Book:
    code: str
    title: str
    author: str

    def __str__(self) -> str:
        return f"{self.title} — {self.author} ({self.code})"


@dataclass
class Reader:
    card: str
    name: str


@dataclass
class Loan:
    book_code: str
    reader_card: str
    issued_on: date
    due_on: date
    returned_on: date | None = None

    @property
    def active(self) -> bool:
        return self.returned_on is None
