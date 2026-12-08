from datetime import date, timedelta
import pytest
from models import Book, Reader
from service import LendingError, Library
from storage import MemoryStorage

TODAY = date(2025, 2, 1)


@pytest.fixture
def library():
    books = {
        f"bk{number}": Book(f"bk{number}", f"Книга {number}", "Пушкин")
        for number in range(1, 5)
    }
    readers = {"r1": Reader("r1", "Аня")}
    return Library(MemoryStorage(books, readers))


def test_search_ignores_case(library):
    assert len(library.search(" пушкин ")) == 4


def test_loan_lasts_fourteen_days(library):
    loan = library.issue("bk1", "r1", TODAY)
    assert loan.due_on == TODAY + timedelta(days=14)


def test_cannot_issue_same_book_twice(library):
    library.issue("bk1", "r1", TODAY)
    with pytest.raises(LendingError, match="уже выдана"):
        library.issue("bk1", "r1", TODAY)


def test_fourth_active_loan_is_rejected(library):
    for code in ("bk1", "bk2", "bk3"):
        library.issue(code, "r1", TODAY)
    with pytest.raises(LendingError, match="три книги"):
        library.issue("bk4", "r1", TODAY)


def test_return_makes_book_available_again(library):
    first = library.issue("bk1", "r1", TODAY)
    library.receive("bk1", TODAY)
    second = library.issue("bk1", "r1", TODAY)
    assert not first.active
    assert second.active


def test_loan_is_overdue_only_after_due_date(library):
    loan = library.issue("bk1", "r1", TODAY)
    assert list(library.overdue(loan.due_on)) == []
    assert list(library.overdue(loan.due_on + timedelta(days=1))) == [loan]


def test_returned_loan_is_absent_from_overdue_report(library):
    loan = library.issue("bk1", "r1", TODAY)
    later = loan.due_on + timedelta(days=1)
    library.receive("bk1", later)
    assert list(library.overdue(later)) == []


def test_cannot_receive_unissued_book(library):
    with pytest.raises(LendingError, match="Активная выдача не найдена"):
        library.receive("bk1", TODAY)
