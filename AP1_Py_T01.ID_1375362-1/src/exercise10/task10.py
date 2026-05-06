def main():
    result = []

    try:
        result = input_data()
    except ValueError as error:
        print(f"{error} \n")
    except EOFError:
        print("Incorrect input\n")
   
    if result:
        cost = calculate_data(result[0], result[1])
        if cost is None:
            print("It is impossible to repair all the equipment\n")
        else:
            print(cost)


def input_data():
    units, required_time = map(int, input().split())

    if units <= 0 or required_time <= 0:
        raise ValueError("Input must be naturals numbers\n")
    
    devices = [] 
    
    for _ in range(units):
        year, price, work_time = map(int, input().split())
        if year <= 0 or price <= 0 or work_time <= 0:
            raise ValueError("Input must be naturals numbers\n")
        else:
            # Кортеж из трёх значений создаётся с помощью круглых скобок ( ).
            # Затем этот кортеж добавляется как один элемент в список devices.
            # Если написать без скобок возникла бы ошибка, 
            # так как append принимает только один аргумент, а здесь три.
            devices.append((year, price, work_time))
            
    if not devices:
        raise ValueError("No devices provided\n") 
                
    return devices, required_time

def calculate_data(devices, required_time):
    devices.sort(key=lambda sort_year: sort_year[0])
    
    min_cost = None
    n = len(devices)
    
    for i in range(n):
        for j in range(i+1, n):
            if devices[i][0] == devices[j][0]:
                total_time = devices[i][2] + devices[j][2]
                if required_time == total_time: 
                    total_cost = devices[i][1] + devices[j][1]
                    if min_cost is None or min_cost > total_cost:
                        min_cost = total_cost
    return min_cost

if __name__=="__main__":
    main()