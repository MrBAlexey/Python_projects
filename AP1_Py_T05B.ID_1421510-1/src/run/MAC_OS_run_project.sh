#!/bin/bash
# MAC_OS_run_project.sh — TicTacToe для macOS (SQLite)

set -e
reset

#0. Очистка
echo "Полная очистка..."
deactivate 2>/dev/null || true
rm -rf .venv .env instance/tictactoe.db instance/ =3.1.0 __pycache__ */__pycache__ */*/__pycache__  */*/*/__pycache__ 

#1. Установка софта
# Homebrew (если нет)
if if ! brew --version >/dev/null 2>&1;
then
    /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
fi

# Python 3.11+ (если нет)
f ! python3 --version 2>&1 | grep -q "Python 3.1[1-9]\|Python 3.[2-9]";
then
    echo "Python3.11"
    brew install python@3.11
fi

#2. Создание папки БД
echo "Создание папки БД..."
mkdir -p "$(pwd)/instance"

#3. Создание виртуального окружения
echo "Виртуальное окружение..."
python3 -m venv .venv
source .venv/bin/activate

#4. Установка зависимостей 
echo "Установка..."
pip install --upgrade pip --timeout 60
pip install Flask==3.1.3 Flask-SQLAlchemy==3.1.1 \
    Flask-JWT-Extended==4.6.0 python-dotenv==1.0.1 werkzeug>=3.1.0

#5 Создание конфигурационного файла для БД
echo ".env (абсолютный путь SQLite)..."
ABS_PATH=$(pwd)/instance/tictactoe.db
cat > .env << EOF
DATABASE_URL=sqlite:///$ABS_PATH
EOF

#6 Вывод пути БД
echo "Проверка пути..."
echo "База будет создана: $ABS_PATH"
ls -la instance/

#7 запуск сервера 
echo "Запуск сервера..."
python3 main.py

#8 Очистка 
wait
deactivate 2>/dev/null || true
rm -rf .venv .env instance/tictactoe.db instance/ =3.1.0 __pycache__ */__pycache__ */*/__pycache__  */*/*/__pycache__ 
echo "Окружение удалено"