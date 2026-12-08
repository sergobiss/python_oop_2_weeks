titles = ["Мастер и Маргарита", "Ревизор", "Капитанская дочка"]
query = input("Поиск по названию: ").strip().casefold()

matches = 0
for title in titles:
    if query in title.casefold():
        print(title)
        matches += 1

if matches == 0:
    print("Совпадений нет.")
