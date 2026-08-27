from flask import Flask, render_template
import folium

app = Flask(__name__)
@app.route('/')
def home():
    return '''
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <title>🏍️ Intruder VL1500 — База знаний</title>
        <style>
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
            <a href="/yandex-map" class="button">🗺️ Карта участников (Яндекс)</a>
            <a href="/map">🗺️ Карта (Folium)</a>
            <a href="/about">📖 О проекте</a>
	    <a href="/3d-shop" class="button">🛒 Магазин 3D деталей</a>
        </div>
    </body>
    </html>
    '''

@app.route('/map')
def map_view():
    m = folium.Map(location=[54.193, 37.617], zoom_start=6)
    folium.Marker(
        [54.193, 37.617],
        popup='<b>Александр (ПРО100ТИТОВ)</b><br>Тула',
        tooltip='ПРО100ТИТОВ'
    ).add_to(m)
    m.save('templates/map.html')
    with open('templates/map.html', 'r') as f:
        return f.read()

@app.route('/about')
def about():
    return '''
    <h1>📖 О проекте</h1>
    <p>Этот проект создан для владельцев Suzuki Intruder VL1500.</p>
    <p>Автор: Александр (ПРО100ТИТОВ)</p>
    <p>Цель: собрать всю информацию по мотоциклу в одном месте и объединить сообщество.</p>
    <a href="/">⬅️ Назад</a>
    '''
@app.route('/yandex-map')
def yandex_map():
    return render_template('yandex_map.html')

@app.route('/3d-shop')
def three_d_shop():
    return render_template('3d_shop.html')

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
