"""Абстрактное хранилище и его реализации (JSON и в памяти)."""
from abc import ABC, abstractmethod
from dataclasses import asdict
from datetime import date
import json
from pathlib import Path

from exceptions import StorageError
from models import Book, Loan, Reader


class Storage(ABC):
    """Интерфейс хранилища данных библиотеки."""

    @abstractmethod
    def load(self) -> tuple[dict[str, Book], dict[str, Reader], list[Loan]]:
        """Загружает книги, читателей и историю выдач."""
        raise NotImplementedError

    @abstractmethod
    def save(
        self,
        books: dict[str, Book],
        readers: dict[str, Reader],
        loans: list[Loan],
    ) -> None:
        """Сохраняет текущее состояние библиотеки."""
        raise NotImplementedError


class InMemoryStorage(Storage):
    """Хранилище в оперативной памяти (удобно для модульных тестов)."""

    def __init__(
        self,
        books: dict[str, Book] | None = None,
        readers: dict[str, Reader] | None = None,
        loans: list[Loan] | None = None,
    ) -> None:
        self._books = dict(books) if books is not None else {}
        self._readers = dict(readers) if readers is not None else {}
        self._loans = list(loans) if loans is not None else []

    def load(self) -> tuple[dict[str, Book], dict[str, Reader], list[Loan]]:
        return dict(self._books), dict(self._readers), list(self._loans)

    def save(
        self,
        books: dict[str, Book],
        readers: dict[str, Reader],
        loans: list[Loan],
    ) -> None:
        self._books = dict(books)
        self._readers = dict(readers)
        self._loans = list(loans)


class JsonStorage(Storage):
    """Файловое хранилище в формате JSON с атомарной перезаписью."""

    def __init__(self, path: str | Path) -> None:
        self.path = Path(path)

    def load(self) -> tuple[dict[str, Book], dict[str, Reader], list[Loan]]:
        if not self.path.exists():
            return {}, {}, []

        try:
            raw_text = self.path.read_text(encoding="utf-8")
            data = json.loads(raw_text)
        except (OSError, ValueError) as error:
            raise StorageError(f"Не удалось прочитать файл {self.path}: {error}") from error

        if not isinstance(data, dict):
            raise StorageError("Некорректная структура JSON: ожидался объект.")

        try:
            books = {
                row["code"]: Book(
                    code=row["code"],
                    title=row["title"],
                    author=row["author"],
                )
                for row in data.get("books", [])
            }
            readers = {
                row["card"]: Reader(
                    card=row["card"],
                    name=row["name"],
                )
                for row in data.get("readers", [])
            }
            loans: list[Loan] = []
            for row in data.get("loans", []):
                returned = row.get("returned_on")
                loan = Loan(
                    book_code=row["book_code"],
                    reader_card=row["reader_card"],
                    issued_on=date.fromisoformat(row["issued_on"]),
                    due_on=date.fromisoformat(row["due_on"]),
                    returned_on=date.fromisoformat(returned) if returned is not None else None,
                )
                if loan.book_code not in books or loan.reader_card not in readers:
                    raise StorageError("В выдаче указана неизвестная книга или читатель.")
                loans.append(loan)
        except (KeyError, TypeError, ValueError) as error:
            raise StorageError(f"Некорректные данные в JSON: {error}") from error

        return books, readers, loans

    def save(
        self,
        books: dict[str, Book],
        readers: dict[str, Reader],
        loans: list[Loan],
    ) -> None:
        payload = {
            "books": [asdict(book) for book in books.values()],
            "readers": [asdict(reader) for reader in readers.values()],
            "loans": [
                asdict(loan)
                | {
                    "issued_on": loan.issued_on.isoformat(),
                    "due_on": loan.due_on.isoformat(),
                    "returned_on": loan.returned_on.isoformat() if loan.returned_on else None,
                }
                for loan in loans
            ],
        }
        temporary = self.path.with_suffix(self.path.suffix + ".tmp")
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            temporary.write_text(
                json.dumps(payload, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
            temporary.replace(self.path)
        except OSError as error:
            raise StorageError(f"Не удалось сохранить файл {self.path}: {error}") from error
