import asyncio
import sys
from pathlib import Path
from core.downloader import download_images_batch
from utils.path_validator import validate_save_path
from utils.signals import setup_signal_handler

async def main():
    # Настройка graceful shutdown
    setup_signal_handler()
    
    # Валидация пути сохранения
    save_path = validate_save_path()
    
    # Сбор URL
    urls = []
    print("Введите ссылки (Enter для завершения):")
    while url := input("Ссылка:\n").strip():
        urls.append(url)
    
    if not urls:
        print("Нет ссылок для загрузки")
        return
    
    print(f"\nЗагружаю {len(urls)} изображений...")
    
    # Основная загрузка
    results = await download_images_batch(urls, str(save_path))
    
    # Вывод результатов
    from ui.reporter import print_results_table
    print_results_table(results)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nПрограмма завершена пользователем")
