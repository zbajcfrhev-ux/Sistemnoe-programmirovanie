# Практическое задание № 2 (вариант 18)
# Подсчёт количества строк в файле; файл закрывается в блоке finally

import sys


def count_lines(file_name):
    file = None  # Инициализируем переменную для хранения файла
    try:
        file = open(file_name, "r", encoding="utf-8")  # Открываем файл для чтения
        lines = file.readlines()  # Читаем все строки файла
        print(f"Количество строк в файле '{file_name}': {len(lines)}")
    except FileNotFoundError:  # Обработка ошибки, если файл не найден
        print(f"Ошибка: файл '{file_name}' не найден.")
    except OSError as error:  # Обработка других ошибок ввода-вывода
        print(f"Ошибка при чтении файла: {error}")
    finally:
        # Выполняется всегда, независимо от того, произошла ошибка или нет
        if file is not None:
            file.close()  # Закрываем файл, если он был открыт
            print("Файл закрыт.")
        else:
            print("Файл не был открыт.")


# Пример использования функции
if __name__ == "__main__":
    # Имя файла можно передать аргументом командной строки, по умолчанию — example.txt
    file_name = sys.argv[1] if len(sys.argv) > 1 else "example.txt"
    count_lines(file_name)
