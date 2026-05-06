def palindrome():
    input_num = int(input())
    exit_flag = False

    if input_num < 0:
        exit_flag = False
    else:
        original_num = input_num
        reversed_num = 0

        while input_num != 0:
            reversed_num = reversed_num * 10 + input_num % 10
            input_num //= 10
            # // - целочисленное деление(без остатка) - отбрасывает дробную часть      
        
        exit_flag = original_num == reversed_num
    
    return exit_flag


def main():
    print(palindrome())

if __name__ == "__main__":
    main()