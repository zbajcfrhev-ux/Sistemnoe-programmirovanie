# Практическое задание № 3 (вариант 18)
# Запись текста в файл с обработкой ошибок записи (блоки try / except / else)


def write_to_file(file_name, text):
    try:
        with open(file_name, "w", encoding="utf-8") as file:  # Открываем файл для записи
            file.write(text)  # Записываем текст в файл
    except OSError as error:  # Обработка ошибок записи (нет папки, нет прав и т. п.)
        print(f"Ошибка записи в файл '{file_name}': {error}")
    else:
        # Блок else выполняется только в том случае, если исключения не возникло
        print(f"Текст успешно записан в файл '{file_name}'.")
        with open(file_name, "r", encoding="utf-8") as file:
            print("Содержимое файла:")
            print(file.read())


# Пример использования функции
if __name__ == "__main__":
    file_name = input("Введите имя файла: ")
    text = input("Введите текст для записи: ")
    write_to_file(file_name, text)
