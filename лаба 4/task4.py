# Задание 3, вариант 1
# Площадь пересечения n прямоугольников без хранения их габаритов

# Ввод количества прямоугольников
n = int(input("Введите количество прямоугольников n: "))

# Вводим габариты первого прямоугольника
a = float(input("a = "))
b = float(input("b = "))
c = float(input("c = "))
d = float(input("d = "))

# Границы пересечения совпадают с первым прямоугольником
left = a
right = b
bottom = c
top = d

# Последовательно вводим остальные прямоугольники и сужаем пересечение
for i in range(1, n):
    a = float(input("a = "))
    b = float(input("b = "))
    c = float(input("c = "))
    d = float(input("d = "))

    left = max(left, a)       # Самая правая из левых границ
    right = min(right, b)     # Самая левая из правых границ
    bottom = max(bottom, c)   # Самая верхняя из нижних границ
    top = min(top, d)         # Самая нижняя из верхних границ

# Если пересечение не пустое, вычисляем его площадь, иначе площадь равна 0
if right > left and top > bottom:
    area = (right - left) * (top - bottom)
else:
    area = 0

print("Площадь пересечения:", area)
