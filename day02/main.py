title = "Мастер и Маргарита"
author = "Михаил Булгаков"
code = "bk1"
loan_days = 14
returned_on = None

print(f"{code}: {title} — {author}")
print(f"Срок выдачи: {loan_days} дней ({loan_days // 7} недели)")

active_loans = int(input("Сколько книг уже на руках? "))
book_is_available = True

if active_loans < 0:
    print("Число книг не может быть отрицательным.")
elif not book_is_available:
    print("Книгу уже выдали.")
elif active_loans >= 3:
    print("Лимит исчерпан.")
else:
    print("Можно выдать книгу.")
