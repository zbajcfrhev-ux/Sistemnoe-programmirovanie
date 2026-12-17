# Задание 3, вариант 3
# Проверка выпуклости четырёхугольника ABCD по координатам его вершин.
# Четырёхугольник выпуклый, если векторные произведения всех пар соседних
# сторон имеют одинаковый знак и не равны нулю.

print("Введите координаты вершин четырёхугольника ABCD:")
ax = float(input("x вершины A: "))
ay = float(input("y вершины A: "))
bx = float(input("x вершины B: "))
by = float(input("y вершины B: "))
cx = float(input("x вершины C: "))
cy = float(input("y вершины C: "))
dx = float(input("x вершины D: "))
dy = float(input("y вершины D: "))

# Векторные произведения соседних сторон: AB x BC, BC x CD, CD x DA, DA x AB
c1 = (bx - ax) * (cy - by) - (by - ay) * (cx - bx)
c2 = (cx - bx) * (dy - cy) - (cy - by) * (dx - cx)
c3 = (dx - cx) * (ay - dy) - (dy - cy) * (ax - dx)
c4 = (ax - dx) * (by - ay) - (ay - dy) * (bx - ax)

eps = 1e-9  # Допуск для сравнения вещественных чисел с нулём

if abs(c1) < eps or abs(c2) < eps or abs(c3) < eps or abs(c4) < eps:
    print("Четырёхугольник не является выпуклым: три точки лежат на одной прямой.")
elif (c1 > 0 and c2 > 0 and c3 > 0 and c4 > 0) or \
     (c1 < 0 and c2 < 0 and c3 < 0 and c4 < 0):
    print("Четырёхугольник является выпуклым.")
else:
    print("Четырёхугольник не является выпуклым.")
