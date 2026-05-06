from pathlib import Path

def validate_save_path():
    """Валидация пути - работает с относительными/абсолютными путями на всех ОС"""
    while True:
        inpt_pth = input("Введите путь:\n").strip()
        try:
            # Path.resolve() делает абсолютный путь и нормализует для ОС
            resolved_path = Path(inpt_pth).resolve()
            resolved_path.mkdir(exist_ok=True, parents=True)
            
            # Тест записи
            test_file = resolved_path / '.test'
            test_file.write_text("")
            test_file.unlink()
            print(f"Путь подтвержден: {resolved_path}")
            return resolved_path
        except PermissionError:
            print("Нет прав на запись. Введите другой путь:")
        except Exception as e:
            print(f"Ошибка пути: {e}")
