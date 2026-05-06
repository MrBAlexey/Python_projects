def main():
    try:
        input_str()
    except ValueError as exception:
        # При появлении ошибки выводим сообщение и завершаем программу
        print(exception)
        main()

def input_str():

    data = input("input float number\n")
    # Убираем пробелы с начала и конца
    data = data.strip()

    if not data:
        raise ValueError("Incorect input, float number excluded")
    else: 
        result = 2 * parse_and_calculate(data)
        print(f"{result:.3f}")

def parse_and_calculate(data):

    string = ""
    sign = 1
    integer = 0
    mantisa = 0
    exponenta = 1
    dot = False
    dot_seeker = False

    if data[0] == '-':
        sign = -1
        string = data[1:]
    else:
        string = data

    str_length = len(string)

    for i in range(str_length):
        if string[i] == '.':
            dot_seeker = dot_seek(string, i)
            
            if dot_seeker and not dot:
                dot = True
            elif dot_seeker and dot:
                raise ValueError("Wrong format: two dots")
      # Если цифра
        elif '0' <= string[i] <= '9':
                # ord() - возвращает номер ASCII символа
                digit = ord(string[i]) - ord('0')

                # целая часть
                if not dot:
                    # Сдвигаем влево и добавляем число
                    integer = integer * 10 + digit
                # Дробная часть
                else:
                    mantisa = mantisa * 10 + digit
                    exponenta *= 10
        else:
            raise ValueError("wrong format")

    number = sign * (integer + (mantisa / exponenta))

    return number


def dot_seek(string, i):

    dot_seeker = False
    
    if string[i] == '.' and dot_seeker == False:
        dot_seeker = True
        return dot_seeker
    elif string[i] == '.' and dot_seeker == True:
        return dot_seeker

if __name__=="__main__":
    main()