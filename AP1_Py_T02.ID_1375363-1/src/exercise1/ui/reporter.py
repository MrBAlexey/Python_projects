from prettytable import PrettyTable

def print_results_table(results):
    """PrettyTable с авто-масштабированием под длину ссылок"""
    table = PrettyTable()
    table.field_names = ["Ссылка", "Статус"]
    table.align["Ссылка"] = "l"  # Выравнивание по левому краю
    table.align["Статус"] = "c"  # По центру
    
    for result in results:
        if isinstance(result, Exception):
            table.add_row(["Ошибка создания задачи", "Ошибка"])
            continue
            
        url, status = result
        status_display = "Успех" if "Успех" in str(status) else "Ошибка"
        table.add_row([url, status_display])
    
    print("\nСводка:")
    print(table)
