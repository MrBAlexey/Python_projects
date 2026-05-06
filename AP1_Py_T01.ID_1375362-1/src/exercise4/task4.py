def main():
    
    check()
    
def triangle_calculate(number):
    triangle = [[] for _ in range(number)]
    prev1 = 0
    prev2 = 0

    for i in range(number): 
        triangle[i].append(1)
        for j in range(1, i): 
            prev1 = triangle[i - 1][j]
            prev2 = triangle[i - 1][j - 1]

            triangle[i].append(prev1 + prev2)
        if i > 0:
            triangle[i].append(1)
    
    for row in triangle:
       print(*row)

def check():
    try:
        number = int(input()) 
        if 0 < number:
            triangle_calculate(number)
        else:
            print("input must be more than 0")
            check()
    except ValueError: 
        print("Natural number was expected")
        check()


if __name__=="__main__":
    main()