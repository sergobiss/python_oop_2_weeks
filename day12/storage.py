from abc import ABC, abstractmethod
from dataclasses import asdict
import json
from datetime import date
from pathlib import Path
from models import Book, Loan, Reader


class Storage(ABC):
    @abstractmethod
    def load(self):
        raise NotImplementedError

    @abstractmethod
    def save(self, books, readers, loans):
        raise NotImplementedError


class MemoryStorage(Storage):
    def __init__(self, books=None, readers=None, loans=None):
        self.data = (
            books if books is not None else {},
            readers if readers is not None else {},
            loans if loans is not None else [],
        )

    def load(self):
        return self.data

    def save(self, books, readers, loans):
        self.data = books, readers, loans


class JsonStorage(Storage):
    def __init__(self, path):
        self.path = Path(path)

    def load(self):
        try:
            text = self.path.read_text(encoding="utf-8")
        except FileNotFoundError:
            return {}, {}, []
        data = json.loads(text)
        books = {row["code"]: Book(**row) for row in data["books"]}
        readers = {row["card"]: Reader(**row) for row in data["readers"]}
        loans = []
        for row in data["loans"]:
            returned = row["returned_on"]
            loan = Loan(
                row["book_code"],
                row["reader_card"],
                date.fromisoformat(row["issued_on"]),
                date.fromisoformat(row["due_on"]),
                date.fromisoformat(returned) if returned is not None else None,
            )
            if loan.book_code not in books or loan.reader_card not in readers:
                raise ValueError("В выдаче указана неизвестная книга или читатель.")
            loans.append(loan)
        return books, readers, loans

    def save(self, books, readers, loans):
        data = {
            "books": [asdict(book) for book in books.values()],
            "readers": [asdict(reader) for reader in readers.values()],
            "loans": [
                asdict(loan) | {
                    "issued_on": loan.issued_on.isoformat(),
                    "due_on": loan.due_on.isoformat(),
                    "returned_on": loan.returned_on.isoformat() if loan.returned_on else None,
                }
                for loan in loans
            ],
        }
        temporary = self.path.with_suffix(".tmp")
        text = json.dumps(data, ensure_ascii=False, indent=2)
        temporary.write_text(text, encoding="utf-8")
        temporary.replace(self.path)
