
def main():

    file = open('./input.txt', 'r')

    print(*seek_shape(file))
    
    file.close()

def seek_shape(file):
    
    matrix = [list(map(int, line.split())) for line in file]

    matrix_length = len(matrix) # Размер матрицы (количество её элементов)
    visited = [[False]*matrix_length for _ in range(matrix_length)] # Посещённые ячейки

    squares_shape_counter = 0
    circles_shape_counter = 0

    # Двигаемся по столбцу matrix
    for i in range(matrix_length):
        # Двигаемся по строке matrix
        for j in range(matrix_length):
            # Если ячейка равна 1 и мы её ещё не посещали — начинаем новую фигуру
            if matrix[i][j] == 1 and not visited[i][j]:
                stack = [(i, j)] # список с кортежами
                shape = [] # Координаты всех ячеек текущей фигуры

                # Стек для обхода (работает по типу  LIFO (последним вошёл — первым вышел))
                while stack:
                    x, y = stack.pop() # Берём последние координаты из стека + удаляем их из стека

                    # Проверяем, что координаты в пределах матрицы
                    # и что ячейка ещё не посещалась и равна 1
                    if 0 <= x < matrix_length and 0 <= y < matrix_length and not visited[x][y] and matrix[x][y] == 1:  
                        visited[x][y] = True # Отмечаем как посещённую
                        shape.append((x, y)) # Добавляем координаты в текущую фигуру

                        # Добавляем в стек соседние координаты (вверх, вниз, влево, вправо)
                        stack.extend([
                            (x - 1, y),  # вверх
                            (x + 1, y),  # вниз
                            (x, y - 1),  # влево
                            (x, y + 1)   # вправо
                        ])
                        
                # Определяем фигуру и добавляем к счётчику
                square, circle = (determine_shape(shape))
                squares_shape_counter += square
                circles_shape_counter += circle

    return squares_shape_counter, circles_shape_counter



def determine_shape(shape):

    if len(shape) > 1:
        square = 0
        circle = 0

        # Передаём координаты в переменные
        height, width = zip(*shape)

        height = max(height) - min(height) + 1 
        width = max(width) - min(width) + 1

        # Квадрат / не квадрат:
        if height == width and len(shape) == height * width:
            square += 1
        else: 
            circle += 1
    
        return square, circle
    
    return (0, 0)
    
    

if __name__=="__main__":
    main()