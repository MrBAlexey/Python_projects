import numpy 


def text_input():
    x, y, z  = map(float, input("Введите координаты вектора через пробел: ").split())

    return  x, y, z

def scalar_product():
    vector_1 = numpy.array(text_input())
    vector_2 = numpy.array(text_input())

    return numpy.dot(vector_1, vector_2)

def main():    
    print(scalar_product())
    
if __name__ == "__main__":
    main()