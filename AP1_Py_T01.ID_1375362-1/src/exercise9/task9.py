def main():
    # Считываем степень многочлена N и точку x
    N, x = input().split()
    N = int(N)
    x = float(x)
    
    # Считываем коэффициенты многочлена, начиная со старшей степени
    coeffs = [float(input()) for _ in range(N + 1)]
    
    # Вычисляем значение производной в точке x
    result = 0.0
    for i in range(N):
        # степень текущего члена многочлена: N - i
        power = N - i
        # вычисляем производную: power * coeffs[i] * x^(power - 1) (** - возведение в степень)
        result += power * coeffs[i] * (x ** (power - 1))
    
    # Выводим результат с точностью 3 знака после запятой
    print(f"{result:.3f}")

if __name__=="__main__":
    main()