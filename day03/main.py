titles = ["Мастер и Маргарита", "Ревизор", "Капитанская дочка"]

for number in range(len(titles)):
    print(f"{number + 1}. {titles[number]}")

command = ""
while command != "0":
    command = input("1 — сколько книг, 0 — выход: ")
    if command == "1":
        print(f"Книг: {len(titles)}")
    elif command != "0":
        print("Неизвестная команда.")
