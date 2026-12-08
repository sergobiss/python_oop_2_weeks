"""Тесты сервиса Library, исключений, декоратора логирования и хранилищ."""
from datetime import date, timedelta
from pathlib import Path
import sys
import tempfile
import unittest

LIBRARY_DIR = Path(__file__).resolve().parent.parent
if str(LIBRARY_DIR) not in sys.path:
    sys.path.insert(0, str(LIBRARY_DIR))

from exceptions import (
    BookNotAvailableError,
    BookNotFoundError,
    DuplicateBookError,
    DuplicateReaderError,
    LoanNotFoundError,
    ReaderLimitError,
    ReaderNotFoundError,
    StorageError,
    ValidationError,
)
from models import Book, Reader
from services import Library
from storage import InMemoryStorage, JsonStorage

TODAY = date(2025, 2, 1)


class TestLibraryServices(unittest.TestCase):
    def setUp(self):
        books = {
            f"bk{i}": Book(f"bk{i}", f"Книга {i}", "Александр Пушкин")
            for i in range(1, 5)
        }
        books["bk5"] = Book("bk5", "Ревизор", "Николай Гоголь")
        readers = {"r1": Reader("r1", "Аня")}
        self.library = Library(InMemoryStorage(books=books, readers=readers))

    # --- Книги ---

    def test_add_and_remove_book(self):
        book = self.library.add_book("BK9", "Война и мир", "Лев Толстой")
        self.assertEqual(book.code, "bk9")
        self.assertIn("bk9", self.library.books)

        removed = self.library.remove_book("bk9")
        self.assertEqual(removed.code, "bk9")
        self.assertNotIn("bk9", self.library.books)

    def test_add_book_validation_and_duplicate(self):
        with self.assertRaises(ValidationError):
            self.library.add_book("", "Без кода", "Автор")
        with self.assertRaises(DuplicateBookError):
            self.library.add_book("bk1", "Дубль", "Автор")

    def test_remove_missing_or_loaned_book(self):
        with self.assertRaises(BookNotFoundError):
            self.library.remove_book("bk999")

        self.library.issue_book("bk1", "r1", today=TODAY)
        with self.assertRaises(BookNotAvailableError):
            self.library.remove_book("bk1")

    def test_search_and_only_available(self):
        self.assertEqual(len(self.library.search_books("  пушкин ")), 4)
        self.assertEqual(len(self.library.search_books("ревизор")), 1)

        self.library.issue_book("bk1", "r1", today=TODAY)
        self.assertEqual(len(self.library.search_books("пушкин", only_available=True)), 3)
        self.assertEqual(len(self.library.list_books(only_available=True)), 4)

    # --- Читатели ---

    def test_register_reader_and_duplicate(self):
        reader = self.library.register_reader("R2", "Илья")
        self.assertEqual(reader.card, "r2")
        self.assertIn("r2", self.library.readers)

        with self.assertRaises(DuplicateReaderError):
            self.library.register_reader("r2", "Другой Илья")
        with self.assertRaises(ValidationError):
            self.library.register_reader("r3", "   ")

    # --- Выдача, лимиты, возврат и просрочка ---

    def test_issue_lasts_fourteen_days(self):
        loan = self.library.issue_book("bk1", "r1", today=TODAY)
        self.assertEqual(loan.issued_on, TODAY)
        self.assertEqual(loan.due_on, TODAY + timedelta(days=14))
        self.assertTrue(loan.active)

    def test_issue_unknown_book_or_reader(self):
        with self.assertRaises(BookNotFoundError):
            self.library.issue_book("bk999", "r1", today=TODAY)
        with self.assertRaises(ReaderNotFoundError):
            self.library.issue_book("bk1", "r999", today=TODAY)

    def test_cannot_issue_same_book_twice(self):
        self.library.issue_book("bk1", "r1", today=TODAY)
        with self.assertRaises(BookNotAvailableError):
            self.library.issue_book("bk1", "r1", today=TODAY)

    def test_reader_limit_three_books(self):
        for code in ("bk1", "bk2", "bk3"):
            self.library.issue_book(code, "r1", today=TODAY)
        with self.assertRaises(ReaderLimitError):
            self.library.issue_book("bk4", "r1", today=TODAY)

    def test_return_book_and_reissue(self):
        first = self.library.issue_book("bk1", "r1", today=TODAY)
        returned = self.library.return_book("bk1", today=TODAY + timedelta(days=2))
        self.assertIs(first, returned)
        self.assertFalse(first.active)

        second = self.library.issue_book("bk1", "r1", today=TODAY + timedelta(days=3))
        self.assertTrue(second.active)

    def test_cannot_return_unissued_book(self):
        with self.assertRaises(LoanNotFoundError):
            self.library.return_book("bk1", today=TODAY)

    def test_overdue_report(self):
        loan = self.library.issue_book("bk1", "r1", today=TODAY)
        self.assertEqual(list(self.library.overdue_loans(today=loan.due_on)), [])
        self.assertEqual(
            list(self.library.overdue_loans(today=loan.due_on + timedelta(days=1))),
            [loan],
        )
        self.library.return_book("bk1", today=loan.due_on + timedelta(days=1))
        self.assertEqual(
            list(self.library.overdue_loans(today=loan.due_on + timedelta(days=2))),
            [],
        )

    # --- Декоратор логирования ---

    def test_operation_log_decorator_records_ok_and_error(self):
        self.library.issue_book("bk1", "r1", today=TODAY)
        self.assertTrue(any("OK issue_book" in entry for entry in self.library.operation_log))

        with self.assertRaises(BookNotAvailableError):
            self.library.issue_book("bk1", "r1", today=TODAY)
        self.assertTrue(any("ERROR issue_book" in entry for entry in self.library.operation_log))

    # --- JsonStorage ---

    def test_json_storage_roundtrip_and_corrupted_file(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / "data.json"
            lib = Library(JsonStorage(path))
            lib.add_book("bk1", "Мастер и Маргарита", "Михаил Булгаков")
            lib.register_reader("r1", "Аня")
            lib.issue_book("bk1", "r1", today=TODAY)
            lib.save()

            reloaded = Library(JsonStorage(path))
            self.assertIn("bk1", reloaded.books)
            self.assertIn("r1", reloaded.readers)
            self.assertEqual(len(reloaded.active_loans()), 1)
            self.assertEqual(reloaded.active_loans()[0].due_on, TODAY + timedelta(days=14))

            # Повреждённый JSON вызывает StorageError
            path.write_text("{broken json", encoding="utf-8")
            with self.assertRaises(StorageError):
                Library(JsonStorage(path))


if __name__ == "__main__":
    unittest.main()
