books = [
    ("bk1", "Мастер и Маргарита", "Михаил Булгаков"),
    ("bk2", "Ревизор", "Николай Гоголь"),
]

title = input("Название новой книги: ").strip()
author = input("Автор: ").strip()
if title and author:
    books.append(("bk3", title, author))

query = input("Поиск по названию или автору: ").strip().casefold()
for code, title, author in books:
    if query in title.casefold() or query in author.casefold():
        print(f"{code}: {title} — {author}")
