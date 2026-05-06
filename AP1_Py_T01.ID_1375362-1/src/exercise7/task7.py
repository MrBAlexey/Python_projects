def main():
    read_data()

def read_data():
    N, M = map(int, input("input row and cols (in format: 3 5)\n").split())
    matrix=[list(map(int, input("input row value (in format 1 2 ...)\n").split())) for _ in range(N)]
    search_route(N, M, matrix)  

def search_route(N, M, matrix):
    second_matrix = [[0] * M for _ in range(N)]

    for rows in range(N):
        for cols in range(M):
            if rows == 0 and cols == 0:           
                second_matrix[0][0] = matrix[0][0]
            elif rows == 0:
                second_matrix[rows][cols] = second_matrix[rows][cols-1] + matrix[rows][cols]
            elif cols == 0:
                second_matrix[rows][cols] = second_matrix[rows-1][cols] + matrix[rows][cols]
            else:
                second_matrix[rows][cols] = matrix[rows][cols] + max(second_matrix[rows-1][cols], second_matrix[rows][cols-1])                

    print(second_matrix[N-1][M-1])


if __name__=="__main__":
    main()