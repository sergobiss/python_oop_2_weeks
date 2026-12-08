import sys
from datetime import date
from pathlib import Path
from service import LendingError, Library
from storage import JsonStorage

MENU = "1 — поиск, 2 — добавить, 3 — выдать, 4 — вернуть, 5 — просрочка, 0 — выход: "


def main():
    if len(sys.argv) > 2:
        print("Укажите один путь к файлу каталога.")
        return

    default_path = Path(__file__).with_name("demo.json")
    path = Path(sys.argv[1]) if len(sys.argv) == 2 else default_path

    try:
        library = Library(JsonStorage(path))
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"Каталог не загружен: {error}")
        return

    while True:
        command = input(MENU)
        try:
            if command == "0":
                return
            if command == "1":
                for book in library.search(input("Название или автор: ")):
                    print(f"{book.code}: {book.title} — {book.author}")
            elif command == "2":
                library.add_book(
                    input("Код: ").strip().lower(),
                    input("Название: ").strip(),
                    input("Автор: ").strip(),
                )
                library.save()
            elif command == "3":
                print("Читатели:", ", ".join(library.readers))
                library.issue(
                    input("Код книги: ").strip().lower(),
                    input("Номер билета: ").strip().lower(),
                    date.today(),
                )
                library.save()
            elif command == "4":
                library.receive(input("Код книги: ").strip().lower(), date.today())
                library.save()
            elif command == "5":
                for loan in library.overdue(date.today()):
                    print(
                        f"{loan.book_code} — читатель {loan.reader_card}"
                        f" до {loan.due_on}"
                    )
            else:
                print("Неизвестная команда.")
        except LendingError as error:
            print(error)
        except OSError as error:
            print(f"Изменение не сохранено: {error}")
            return


if __name__ == "__main__":
    main()
