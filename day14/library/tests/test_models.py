"""Тесты моделей Book, Reader и Loan."""
from datetime import date
from pathlib import Path
import sys
import unittest

LIBRARY_DIR = Path(__file__).resolve().parent.parent
if str(LIBRARY_DIR) not in sys.path:
    sys.path.insert(0, str(LIBRARY_DIR))

from models import Book, Loan, Reader


class TestModels(unittest.TestCase):
    def test_book_str(self):
        book = Book(code="bk1", title="Мастер и Маргарита", author="Михаил Булгаков")
        self.assertEqual(str(book), "[bk1] Мастер и Маргарита — Михаил Булгаков")

    def test_reader_str(self):
        reader = Reader(card="r1", name="Аня")
        self.assertEqual(str(reader), "[r1] Аня")

    def test_loan_active_and_returned(self):
        loan = Loan(
            book_code="bk1",
            reader_card="r1",
            issued_on=date(2025, 2, 1),
            due_on=date(2025, 2, 15),
        )
        self.assertTrue(loan.active)
        self.assertIn("до 2025-02-15", str(loan))

        loan.returned_on = date(2025, 2, 10)
        self.assertFalse(loan.active)
        self.assertIn("возвращена 2025-02-10", str(loan))

    def test_loan_overdue_boundary(self):
        loan = Loan(
            book_code="bk1",
            reader_card="r1",
            issued_on=date(2025, 2, 1),
            due_on=date(2025, 2, 15),
        )
        # В последний день срока книга ещё не просрочена
        self.assertFalse(loan.is_overdue(date(2025, 2, 15)))
        # На следующий день — просрочена
        self.assertTrue(loan.is_overdue(date(2025, 2, 16)))

        # После возврата просрочкой не считается
        loan.returned_on = date(2025, 2, 16)
        self.assertFalse(loan.is_overdue(date(2025, 2, 20)))


if __name__ == "__main__":
    unittest.main()
