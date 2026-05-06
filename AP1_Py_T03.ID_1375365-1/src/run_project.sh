#!/bin/bash
# Скрипт настройки окружения и запуска

echo "Создание виртуального окружения..."
python3 -m venv .venv

echo "Активация окружения..."
source .venv/bin/activate

echo "Установка зависимостей..."
pip install -r requirements.txt

echo "Запуск сервера..."
python main.py

echo "Очистка..."
deactivate
rm -rf .venv __pycache__ */__pycache__ */*/__pycache__
echo "Окружение удалено"
