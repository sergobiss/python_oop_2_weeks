"""Консольный интерфейс (меню и безопасный ввод пользователя)."""
from datetime import date

from exceptions import LibraryError
from services import Library

MENU_TEXT = """
=== Библиотека колледжа ===
1. Показать все книги
2. Показать только доступные книги
3. Найти книгу по названию или автору
4. Добавить книгу
5. Удалить книгу
6. Зарегистрировать читателя
7. Список читателей
8. Выдать книгу
9. Принять возврат
10. Активные выдачи
11. Просроченные выдачи
12. Журнал операций (текущая сессия)
0. Выход
"""


def _print_books(library: Library, books: list) -> None:
    if not books:
        print("Книг не найдено.")
        return
    for book in books:
        status = "выдана" if library.is_book_on_loan(book.code) else "доступна"
        print(f"  {book} — [{status}]")


def _print_loans(library: Library, loans: list, empty_msg: str) -> None:
    if not loans:
        print(empty_msg)
        return
    for loan in loans:
        book = library.books.get(loan.book_code)
        reader = library.readers.get(loan.reader_card)
        book_label = book.title if book else loan.book_code
        reader_label = reader.name if reader else loan.reader_card
        print(
            f"  [{loan.book_code}] «{book_label}» -> "
            f"{reader_label} ({loan.reader_card}), "
            f"выдана {loan.issued_on}, срок до {loan.due_on}"
        )


def run_cli(library: Library) -> None:
    """Запускает цикл интерактивного меню; не падает при ошибках ввода и бизнес-правил."""
    while True:
        print(MENU_TEXT)
        try:
            command = input("Выберите пункт меню: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nРабота завершена.")
            return

        if command == "0":
            print("До свидания!")
            return

        try:
            if command == "1":
                _print_books(library, library.list_books(only_available=False))
            elif command == "2":
                _print_books(library, library.list_books(only_available=True))
            elif command == "3":
                query = input("Запрос (название или автор): ")
                only_free = input("Только доступные? (д/н): ").strip().lower() in ("д", "y", "yes", "да")
                _print_books(library, library.search_books(query, only_available=only_free))
            elif command == "4":
                code = input("Код книги: ")
                title = input("Название: ")
                author = input("Автор: ")
                book = library.add_book(code, title, author)
                library.save()
                print(f"Добавлена книга: {book}")
            elif command == "5":
                code = input("Код книги для удаления: ")
                book = library.remove_book(code)
                library.save()
                print(f"Удалена книга: {book}")
            elif command == "6":
                card = input("Номер читательского билета: ")
                name = input("Имя читателя: ")
                reader = library.register_reader(card, name)
                library.save()
                print(f"Зарегистрирован читатель: {reader}")
            elif command == "7":
                readers = library.list_readers()
                if not readers:
                    print("Читателей пока нет.")
                for reader in readers:
                    count = len(library.reader_active_loans(reader.card))
                    print(f"  {reader} — книг на руках: {count}/{library.MAX_BOOKS_PER_READER}")
            elif command == "8":
                book_code = input("Код книги: ")
                reader_card = input("Номер билета читателя: ")
                loan = library.issue_book(book_code, reader_card, today=date.today())
                library.save()
                print(f"Выдача оформлена: {loan}")
            elif command == "9":
                book_code = input("Код возвращаемой книги: ")
                loan = library.return_book(book_code, today=date.today())
                library.save()
                print(f"Возврат принят: {loan}")
            elif command == "10":
                _print_loans(library, library.active_loans(), "Активных выдач нет.")
            elif command == "11":
                overdue = list(library.overdue_loans(today=date.today()))
                _print_loans(library, overdue, "Просроченных выдач нет.")
            elif command == "12":
                if not library.operation_log:
                    print("Журнал операций пока пуст.")
                for entry in library.operation_log:
                    print(f"  {entry}")
            else:
                print("Неизвестная команда. Введите номер пункта от 0 до 12.")
        except LibraryError as error:
            print(f"Ошибка: {error}")
        except (EOFError, KeyboardInterrupt):
            print("\nОперация прервана.")
            return
