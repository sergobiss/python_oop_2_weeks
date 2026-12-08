books = [
    {"code": "bk1", "title": "Мастер и Маргарита", "author": "Михаил Булгаков"},
    {"code": "bk2", "title": "Ревизор", "author": "Николай Гоголь"},
]

books_by_code = {book["code"]: book for book in books}
authors = {book["author"] for book in books}

code = input("Код книги: ").strip().lower()
book = books_by_code.get(code)
if book is None:
    print("Книга не найдена.")
else:
    print(f"{book['title']} — {book['author']}")

print("Авторы:", ", ".join(sorted(authors)))
