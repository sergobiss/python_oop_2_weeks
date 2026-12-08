from storage import load_books, save_books


def search_books(books, query):
    needle = query.strip().casefold()
    return [
        book for book in books
        if needle in book["title"].casefold() or needle in book["author"].casefold()
    ]


def add_book(books, code, title, author):
    code = code.strip().lower()
    title = title.strip()
    author = author.strip()
    if not code or not title or not author:
        print("Заполните все поля.")
        return False
    if any(book["code"] == code for book in books):
        print("Такой код уже есть.")
        return False
    books.append({"code": code, "title": title, "author": author})
    return True


def main():
    try:
        books = load_books()
    except (OSError, ValueError) as error:
        print(f"Каталог не загружен: {error}")
        return

    while True:
        command = input("1 — показать или найти, 2 — добавить, 0 — выйти: ")
        if command == "0":
            break
        if command == "1":
            query = input("Название или автор (пусто — все): ")
            for book in search_books(books, query):
                print(f"{book['code']}: {book['title']} — {book['author']}")
        elif command == "2":
            if add_book(books, input("Код: "), input("Название: "), input("Автор: ")):
                try:
                    save_books(books)
                except OSError as error:
                    books.pop()
                    print(f"Книга не сохранена: {error}")
                    continue
                print("Книга добавлена.")
        else:
            print("Неизвестная команда.")


if __name__ == "__main__":
    main()
