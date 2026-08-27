# ============================================
# 📦 ПОДКЛЮЧЕНИЕ БИБЛИОТЕК
# ============================================
# Здесь мы подключаем все необходимые модули:
# - csv: для работы с файлом участников
# - random: чтобы разбрасывать метки на карте
# - os: для проверки существования файлов
# - flask: для веб-сервера и маршрутов
# - folium: для создания интерактивных карт
# ============================================

import csv
import random
import os
from flask import Flask, render_template, request, session, redirect, url_for
import folium

# ============================================
# ⚙️ НАСТРОЙКА ПРИЛОЖЕНИЯ
# ============================================

app = Flask(__name__)
app.secret_key = 'supersecretkey_2026'  # Ключ для шифрования сессий (нужно для авторизации)

# Пароль для доступа к карте (его знают только участники сообщества)
COMMUNITY_PASSWORD = "intruder2026"

# ============================================
# 🏠 ГЛАВНАЯ СТРАНИЦА
# ============================================
# Отображается при переходе на сайт.
# Содержит описание проекта и ссылки на все разделы.
# ============================================

@app.route('/')
def home():
    return '''
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <title>🏍️ Intruder VL1500 — База знаний</title>
        <style>
            /* Стили для тёмной темы и оранжевых акцентов */
            body { font-family: Arial, sans-serif; background: #1a1a1a; color: #fff; text-align: center; padding: 50px; }
            a { color: #ff9900; text-decoration: none; font-size: 20px; display: inline-block; margin: 10px; }
            a:hover { color: #ffcc00; }
            .container { max-width: 600px; margin: 0 auto; background: #2a2a2a; padding: 30px; border-radius: 15px; }
            .button { display: inline-block; padding: 12px 24px; background: #ff9900; color: #1a1a1a; border-radius: 8px; font-weight: bold; }
            .button:hover { background: #ffcc00; color: #000; }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>🏍️ Suzuki Intruder VL1500</h1>
            <p>База знаний сообщества <strong>ПРО100ТИТОВ</strong></p>
            <p>Здесь ты найдёшь информацию по ремонту, обслуживанию, а также карту участников.</p>
            <br>
            <a href="/yandex-map" class="button">🗺️ Карта (Яндекс)</a>
            <a href="/map" class="button">🗺️ Карта участников (с паролем)</a>
            <a href="/add-me" class="button">➕ Добавить себя на карту</a>
            <a href="/about">📖 О проекте</a>
            <a href="/3d-shop" class="button">🛒 Магазин 3D деталей</a>
        </div>
    </body>
    </html>
    '''

# ============================================
# 🔐 АВТОРИЗАЦИЯ (ВХОД И ВЫХОД)
# ============================================
# Страница входа по паролю.
# Если пароль правильный — пользователь получает доступ к карте.
# ============================================

@app.route('/login', methods=['GET', 'POST'])
def login():
    error = None
    if request.method == 'POST':
        if request.form['password'] == COMMUNITY_PASSWORD:
            session['logged_in'] = True  # Запоминаем, что пользователь вошёл
            return redirect(url_for('map_view'))
        else:
            error = '❌ Неверный пароль! Попробуй ещё раз.'
    return render_template('login.html', error=error)

@app.route('/logout')
def logout():
    session.pop('logged_in', None)  # Удаляем данные о входе
    return redirect(url_for('home'))

# ============================================
# 📝 ДОБАВЛЕНИЕ УЧАСТНИКА (ФОРМА И СОХРАНЕНИЕ)
# ============================================
# Пользователь заполняет форму (имя, город, телефон).
# Проверяется капча (2+3=5).
# Данные сохраняются в CSV-файл, и карта обновляется.
# ============================================

@app.route('/add-me', methods=['GET', 'POST'])
def add_me():
    if request.method == 'POST':
        # Проверка капчи (защита от ботов)
        captcha = request.form.get('captcha')
        if captcha != '5':
            return render_template('add_me.html', error='Неверный ответ на капчу! Попробуй ещё раз.')

        # Получаем данные из формы
        name = request.form.get('name')
        city = request.form.get('city')
        phone = request.form.get('phone')

        # Сохраняем в CSV-файл (добавляем новую строку)
        with open('participants.csv', 'a', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow([name, city, phone])

        # Пересоздаём карту с новыми данными
        generate_map()

        return render_template('add_me.html', success='✅ Ты добавлен на карту! Она обновится через несколько секунд.')

    return render_template('add_me.html')

# ============================================
# 🗺️ ЗАЩИЩЁННАЯ КАРТА УЧАСТНИКОВ
# ============================================
# Доступна только после ввода пароля.
# Показывает карту с метками всех участников (имя, город, телефон).
# ============================================

@app.route('/map')
def map_view():
    if not session.get('logged_in'):
        return redirect(url_for('login'))  # Если не авторизован — перенаправляем на вход
    with open('templates/map.html', 'r') as f:
        return f.read()

# ============================================
# 🗺️ ГЕНЕРАЦИЯ КАРТЫ (ФОЛИУМ)
# ============================================
# Читает CSV-файл с участниками.
# Для каждого участника создаёт метку на карте.
# Если город не найден — ставит метку в центр России.
# Добавляет случайное смещение для меток из одного города.
# ============================================

def get_coords(city):
    """Возвращает координаты для известных городов."""
    coords = {
        'Тула': [54.193, 37.617],
        'Москва': [55.755, 37.617],
        'Санкт-Петербург': [59.934, 30.335],
        # Здесь можно добавлять новые города по мере поступления участников
    }
    return coords.get(city, [55.0, 60.0])  # Если город не найден — центр России

def generate_map():
    """Создаёт карту на основе данных из participants.csv и сохраняет в templates/map.html"""
    m = folium.Map(location=[55.0, 60.0], zoom_start=5)

    # Если файл с участниками не существует — создаём его с заголовками
    if not os.path.exists('participants.csv'):
        with open('participants.csv', 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['name', 'city', 'phone'])

    # Читаем участников из CSV
    with open('participants.csv', 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            name = row['name']
            city = row['city']
            phone = row['phone']

            # Получаем координаты города и добавляем случайное смещение
            base_lat, base_lon = get_coords(city)
            lat = base_lat + random.uniform(-0.002, 0.002)
            lon = base_lon + random.uniform(-0.002, 0.002)

            # Создаём всплывающее окно с данными
            popup_text = f"<b>{name}</b><br>{city}<br>📞 {phone}"
            folium.Marker(
                [lat, lon],
                popup=popup_text,
                tooltip=name
            ).add_to(m)

    m.save('templates/map.html')  # Сохраняем карту в папку templates

# ============================================
# 🌐 ПУБЛИЧНЫЕ СТРАНИЦЫ (ЯНДЕКС-КАРТА, О ПРОЕКТЕ, 3D-МАГАЗИН)
# ============================================
# Доступны без пароля (для всех посетителей).
# ============================================

@app.route('/yandex-map')
def yandex_map():
    return render_template('yandex_map.html')

@app.route('/about')
def about():
    return '''
    <h1>📖 О проекте</h1>
    <p>Этот проект создан для владельцев Suzuki Intruder VL1500.</p>
    <p>Автор: Александр (ПРО100ТИТОВ)</p>
    <p>Цель: собрать всю информацию по мотоциклу в одном месте и объединить сообщество.</p>
    <a href="/">⬅️ Назад</a>
    '''

@app.route('/3d-shop')
def three_d_shop():
    return render_template('3d_shop.html')

# ============================================
# 🚀 ЗАПУСК СЕРВЕРА
# ============================================
# При первом запуске создаётся карта, если её ещё нет.
# ============================================

if __name__ == '__main__':
    # Если файл с картой ещё не создан — генерируем его
    if not os.path.exists('templates/map.html'):
        generate_map()
    app.run(debug=True, host='0.0.0.0', port=5000)
