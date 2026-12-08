from service import Library
from storage import MemoryStorage

library = Library(MemoryStorage())
library.add_book("lab1", "Учебная книга", "Автор")
print(library.search("учебная")[0].title)
