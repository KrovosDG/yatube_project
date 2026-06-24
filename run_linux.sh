#!/bin/bash
# Скрипт запуска AutoGarage на Linux/Mac

echo "=== AutoGarage — запуск проекта ==="

# Создаём виртуальное окружение если его нет
if [ ! -d "venv" ]; then
    echo "Создаём виртуальное окружение..."
    python3 -m venv venv
fi

# Активируем окружение
source venv/bin/activate

# Устанавливаем зависимости
echo "Устанавливаем зависимости..."
pip install -r requirements.txt -q

# Применяем миграции
echo "Применяем миграции..."
cd yatube
python manage.py migrate

# Запускаем сервер
echo ""
echo "Сервер запущен: http://127.0.0.1:8000/"
echo "Админка:        http://127.0.0.1:8000/admin/"
echo "Для остановки нажми Ctrl+C"
echo ""
python manage.py runserver
