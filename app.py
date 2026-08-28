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
# 📂 ПОДКЛЮЧЕНИЕ КОНФИГУРАЦИИ
# ============================================
# Все настройки вынесены в отдельный файл config.py,
# чтобы код был чистым и понятным.
# ============================================
from config import Config, APP_VERSION, APP_BUILD_DATE, APP_NAME

# ============================================
# ⚙️ ИНИЦИАЛИЗАЦИЯ ПРИЛОЖЕНИЯ
# ============================================
app = Flask(__name__)
app.config.from_object(Config)

# ============================================
# ⚙️ НАСТРОЙКА ПРИЛОЖЕНИЯ
# ============================================

app = Flask(__name__)
app.secret_key = 'supersecretkey_2026'  # Ключ для шифрования сессий (нужно для авторизации)

# Пароль для доступа к карте (его знают только участники сообщества)
COMMUNITY_PASSWORD = "intruder2026"

# ============================================
# 🌐 КОНТЕКСТНЫЙ ПРОЦЕССОР (ДЛЯ ВСЕХ ШАБЛОНОВ)
# ============================================
# Добавляет переменные app_name, app_version, app_build_date
# во все шаблоны автоматически.
# ============================================

@app.context_processor
def inject_version():
    return {
        'app_name': APP_NAME,
        'app_version': APP_VERSION,
        'app_build_date': APP_BUILD_DATE
    }

# ============================================
# 🏠 ГЛАВНАЯ СТРАНИЦА
# ============================================
# Отображается при переходе на сайт.
# Содержит описание проекта и ссылки на все разделы.
# ============================================

@app.route('/')
def home():
    return render_template('home.html')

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
# 🗺️ ЗАЩИЩЁННАЯ КАРТА УЧАСТНИКОВ С НАВИГАЦИЕЙ
# ============================================
# Доступна только после ввода пароля.
# Показывает карту с метками всех участников (имя, город, телефон).
# Кнопки навигации и футер с версией вставляются поверх карты.
# ============================================

@app.route('/map')
def map_view():
    if not session.get('logged_in'):
        return redirect(url_for('login'))

    with open('templates/map.html', 'r') as f:
        map_content = f.read()

    from config import APP_NAME, APP_VERSION, APP_BUILD_DATE

    # Единая плавающая панель внизу с кнопками и футером
    bottom_panel = f'''
    <div style="position: fixed; bottom: 0; left: 0; right: 0; z-index: 1000; 
                background: #1a1a1a; border-top: 2px solid #ff9900;
                padding: 10px 15px;
                display: flex; flex-direction: column; align-items: center; gap: 8px;">
        
        <!-- Кнопки навигации -->
        <div style="display: flex; justify-content: center; gap: 10px; flex-wrap: wrap;">
            <a href="/search" style="display: inline-block; padding: 8px 16px; background: #ff9900; color: #1a1a1a; border-radius: 8px; font-weight: bold; text-decoration: none;">
                🔍 Поиск по городам
            </a>
            <a href="/" style="display: inline-block; padding: 8px 16px; background: #555; color: #fff; border-radius: 8px; font-weight: bold; text-decoration: none;">
                ⬅️ На главную
            </a>
            <a href="/logout" style="display: inline-block; padding: 8px 16px; background: #cc3333; color: #fff; border-radius: 8px; font-weight: bold; text-decoration: none;">
                🚪 Выйти
            </a>
        </div>
        
        <!-- Футер с версией -->
        <div style="text-align: center; color: #666; font-size: 11px; border-top: 1px solid #333; padding-top: 6px; width: 100%;">
            <span>🏍️ {APP_NAME}</span>
            <span style="color: #ff9900; font-weight: bold;">v{APP_VERSION}</span>
            <span>📅 {APP_BUILD_DATE}</span>
            <span>| © ПРО100ТИТОВ</span>
        </div>
    </div>
    '''

    # Вставляем панель в карту перед </html>
    map_with_footer = map_content.replace('</html>', bottom_panel + '</html>')

    with open('templates/map_with_footer.html', 'w') as f:
        f.write(map_with_footer)

    return map_with_footer

# ============================================
# 🔍 ПОИСК УЧАСТНИКОВ ПО ГОРОДУ
# ============================================
# Пользователь вводит город — получает список участников из этого города.
# Данные читаются из participants.csv.
# Доступен только авторизованным пользователям.
# ============================================

@app.route('/search', methods=['GET', 'POST'])
def search():
    if not session.get('logged_in'):
        return redirect(url_for('login'))
    
    results = None
    if request.method == 'POST':
        city = request.form.get('city').strip().lower()
        
        participants = []
        if os.path.exists('participants.csv'):
            with open('participants.csv', 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    participants.append(row)
        
        results = [p for p in participants if p['city'].strip().lower() == city]
    
    return render_template('search.html', results=results)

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
# 🌐 ПУБЛИЧНЫЕ СТРАНИЦЫ
# ============================================
# Доступны без пароля (для всех посетителей).
# ============================================

@app.route('/yandex-map')
def yandex_map():
    return render_template('yandex_map.html')

@app.route('/about')
def about():
    return render_template('about.html')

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
