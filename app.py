from flask import Flask, render_template, request, redirect, url_for, g, session, flash
import sqlite3
import random
import os

app = Flask(__name__)
app.secret_key = 'qaznews-secret-2024'
DATABASE = 'qaznews.db'

ADMIN_LOGIN = 'admin'
ADMIN_PASSWORD = 'admin123'

def admin_required(f):
    from functools import wraps
    @wraps(f)
    def decorated(*args, **kwargs):
        if not session.get('admin'):
            return redirect(url_for('admin_login'))
        return f(*args, **kwargs)
    return decorated

def get_db():
    db = getattr(g, '_database', None)
    if db is None:
        db = g._database = sqlite3.connect(DATABASE)
        db.row_factory = sqlite3.Row
    return db

@app.teardown_appcontext
def close_connection(exception):
    db = getattr(g, '_database', None)
    if db is not None:
        db.close()

def query_db(query, args=(), one=False):
    cur = get_db().execute(query, args)
    rv = cur.fetchall()
    cur.close()
    return (rv[0] if rv else None) if one else rv

def init_db():
    db = sqlite3.connect(DATABASE)
    db.row_factory = sqlite3.Row
    
    db.execute('''CREATE TABLE IF NOT EXISTS categories (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        slug TEXT NOT NULL UNIQUE,
        color TEXT NOT NULL
    )''')
    
    db.execute('''CREATE TABLE IF NOT EXISTS posts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        content TEXT NOT NULL,
        excerpt TEXT NOT NULL,
        category_id INTEGER NOT NULL,
        image TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (category_id) REFERENCES categories(id)
    )''')
    
    db.execute('''CREATE TABLE IF NOT EXISTS ads (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        image TEXT NOT NULL,
        link TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )''')
    
    # Seed data if empty
    count = db.execute('SELECT COUNT(*) FROM categories').fetchone()[0]
    if count == 0:
        categories = [
            ('Политика', 'politika', '#e74c3c'),
            ('Спорт', 'sport', '#27ae60'),
            ('Бизнес', 'biznes', '#2980b9'),
            ('Фильмы', 'filmy', '#8e44ad'),
            ('Культура', 'kultura', '#e67e22'),
            ('Технологии', 'tehnologii', '#16a085'),
        ]
        for cat in categories:
            db.execute('INSERT INTO categories (name, slug, color) VALUES (?, ?, ?)', cat)
        
        posts = [
            # Политика
            ('Казахстан укрепляет дипломатические связи с ЕС',
             'Президент Казахстана провёл переговоры с руководством Европейского союза, направленные на расширение торгово-экономического сотрудничества. В ходе встречи были подписаны ряд меморандумов о взаимопонимании. Стороны договорились об увеличении товарооборота на 30% в течение следующих трёх лет. Особое внимание было уделено вопросам зелёной энергетики и цифровизации экономики. Эксперты оценивают результаты переговоров как исторически значимые для обеих сторон.',
             'Президент провёл переговоры с руководством ЕС по вопросам торгово-экономического сотрудничества.', 1,
             'https://images.unsplash.com/photo-1529107386315-e1a2ed48a620?w=800&q=80'),
            ('Новый закон о цифровизации принят в Мажилисе',
             'Мажилис Парламента Республики Казахстан принял в третьем чтении закон о цифровой трансформации государственного управления. Документ предусматривает перевод 80% государственных услуг в электронный формат до 2026 года. Закон также регулирует вопросы защиты персональных данных граждан. Эксперты отмечают, что принятие закона ускорит модернизацию государственного аппарата. Закон вступит в силу с 1 января следующего года.',
             'Мажилис принял закон о цифровой трансформации госуправления — 80% услуг онлайн к 2026 году.', 1,
             'https://images.unsplash.com/photo-1568393691622-c7ba131d63b4?w=800&q=80'),
            # Спорт
            ('Сборная Казахстана по футболу победила в отборочном матче',
             'Национальная сборная Казахстана одержала уверенную победу в отборочном матче к чемпионату мира. Игра прошла на Центральном стадионе Алматы при полных трибунах. Счёт встречи 3:1 в пользу казахстанцев. Два гола забил нападающий Айбек Жаксыбеков, один мяч на счету Данияра Сейткали. Тренер сборной выразил удовлетворение игрой команды и пообещал продолжать работу в том же духе.',
             'Сборная победила 3:1 в отборочном матче к чемпионату мира. Дубль Жаксыбекова.', 2,
             'https://images.unsplash.com/photo-1508098682722-e99c43a406b2?w=800&q=80'),
            ('Казахстанские боксёры завоевали золото на чемпионате Азии',
             'Команда Казахстана по боксу выступила блестяще на чемпионате Азии, завоевав пять золотых медалей. Турнир проходил в Сеуле и собрал спортсменов из 42 стран. Особо отличился Арман Дженисбеков, одержавший победу в весовой категории до 75 кг. Тренерский штаб отметил высокий уровень подготовки всех участников команды. Казахстан занял первое место в общекомандном зачёте.',
             'Казахстанские боксёры завоевали 5 золотых медалей на чемпионате Азии в Сеуле.', 2,
             'https://images.unsplash.com/photo-1544367567-0f2fcb009e0b?w=800&q=80'),
            # Бизнес
            ('Крупнейший IT-парк открылся в Астане',
             'В столице Казахстана открылся крупнейший в Центральной Азии технологический парк площадью 50 000 квадратных метров. В церемонии открытия приняли участие представители более 100 компаний из 20 стран. Парк предоставит рабочие места для 10 000 специалистов в сфере IT. На территории комплекса расположены офисы ведущих международных технологических компаний, акселератор стартапов и исследовательские лаборатории. Инвестиции в проект составили 500 миллионов долларов.',
             'В Астане открылся крупнейший IT-парк ЦА — 50 000 кв.м, 10 000 рабочих мест, $500 млн инвестиций.', 3,
             'https://images.unsplash.com/photo-1497366216548-37526070297c?w=800&q=80'),
            ('Экспорт казахстанского зерна вырос на 40%',
             'По данным Министерства сельского хозяйства, экспорт зерна из Казахстана в текущем году увеличился на 40% по сравнению с прошлым годом. Основными покупателями стали страны Ближнего Востока и Южной Азии. Урожай зерновых культур в этом году составил рекордные 26 миллионов тонн. Правительство планирует развивать переработку зерна внутри страны для увеличения добавленной стоимости экспортируемой продукции. Аграрный сектор продолжает оставаться ключевым для экономики страны.',
             'Экспорт зерна вырос на 40% — рекордный урожай 26 млн тонн. Основные рынки: Ближний Восток и Южная Азия.', 3,
             'https://images.unsplash.com/photo-1500382017468-9049fed747ef?w=800&q=80'),
            # Фильмы
            ('Казахстанский фильм номинирован на премию Оскар',
             'Казахстанская кинолента «Степной ветер» вошла в короткий список претендентов на премию Оскар в категории «Лучший фильм на иностранном языке». Картина снята режиссёром Асель Нурланова и рассказывает о судьбе семьи казахских кочевников в XX веке. Фильм уже получил признание на ряде международных кинофестивалей, в том числе в Каннах. Это первая казахстанская картина, попавшая в шорт-лист Оскара за последние 15 лет. Съёмки проходили в разных регионах страны в течение двух лет.',
             '«Степной ветер» Асель Нурлановой вошёл в шорт-лист Оскара — первый такой случай за 15 лет.', 4,
             'https://images.unsplash.com/photo-1489599849927-2ee91cede3ba?w=800&q=80'),
            ('Алматинский кинофестиваль собрал рекордную аудиторию',
             'Международный кинофестиваль «Евразия», проходящий в Алматы, установил рекорд посещаемости — более 200 000 зрителей за 10 дней. В программе фестиваля было представлено 150 фильмов из 45 стран мира. Главный приз получила французская картина «Последний свет». Также на фестивале прошли мастер-классы ведущих режиссёров и продюсеров мирового кино. Организаторы объявили о расширении программы в следующем году.',
             'Кинофестиваль «Евразия» в Алматы посетили 200 000 зрителей — рекорд за всё время проведения.', 4,
             'https://images.unsplash.com/photo-1595769816263-9b910be24d5f?w=800&q=80'),
            # Культура
            ('Национальный музей открыл уникальную выставку',
             'Национальный музей Республики Казахстан открыл масштабную выставку «Золото великой степи», посвящённую сакскому периоду истории страны. Экспозиция включает более 500 уникальных артефактов, в том числе ювелирные украшения, оружие и предметы быта. Центральное место занимает реконструкция погребения знатного воина-саки. Выставка продлится шесть месяцев и станет частью масштабной культурной программы в честь годовщины независимости. Ожидается, что выставку посетят свыше 300 000 человек.',
             'Выставка «Золото великой степи» в Нацмузее — 500 артефактов сакского периода. 300 000 ожидаемых гостей.', 5,
             'https://images.unsplash.com/photo-1605647540924-852290f6b0d5?w=800&q=80'),
            ('Казахский театр отмечает 100-летний юбилей',
             'Казахский академический театр драмы имени Мухтара Ауэзова отмечает своё столетие масштабной юбилейной программой. В рамках празднования запланированы гастроли в 10 городах страны и в трёх зарубежных государствах. К юбилею выпущена специальная постановка по произведениям Ауэзова с участием звёзд мирового театра. Театр также открывает новую молодёжную сцену для поддержки начинающих драматургов и режиссёров. История театра неразрывно связана с развитием казахской национальной культуры.',
             'Театр им. Ауэзова отмечает 100 лет: гастроли в 10 городах, новая сцена и юбилейная постановка.', 5,
             'https://images.unsplash.com/photo-1507676184212-d03ab07a01bf?w=800&q=80'),
            # Технологии
            ('Казахстан запустил первый национальный суперкомпьютер',
             'Казахстан запустил первый в истории страны суперкомпьютер, который войдёт в топ-100 мощнейших вычислительных машин мира. Система установлена в Назарбаев Университете в Астане и будет использоваться для научных исследований в области климатологии, биоинформатики и искусственного интеллекта. Производительность суперкомпьютера составляет 5 петафлопс. Проект реализован в партнёрстве с международными технологическими компаниями. Доступ к ресурсам суперкомпьютера получат учёные из всех университетов Казахстана.',
             'Казахстан запустил суперкомпьютер мощностью 5 петафлопс — войдёт в топ-100 мировых систем.', 6,
             'https://images.unsplash.com/photo-1518770660439-4636190af475?w=800&q=80'),
            ('Стартап из Алматы привлёк $10 млн инвестиций',
             'Алматинский стартап AgroTech AI, разрабатывающий решения на основе искусственного интеллекта для сельского хозяйства, привлёк инвестиции в размере $10 миллионов от международного венчурного фонда. Компания использует данные спутников и машинное обучение для прогнозирования урожайности и оптимизации орошения. Продукты стартапа уже применяются на полях общей площадью 500 000 гектаров. Полученные средства будут направлены на расширение в 15 стран Центральной Азии и Ближнего Востока. Команда компании насчитывает 120 специалистов.',
             'AgroTech AI из Алматы получил $10 млн на расширение ИИ-решений для агросектора в 15 странах.', 6,
             'https://images.unsplash.com/photo-1581091226825-a6a2a5aee158?w=800&q=80'),
        ]
        for post in posts:
            db.execute('INSERT INTO posts (title, content, excerpt, category_id, image) VALUES (?, ?, ?, ?, ?)', post)
        
        ads = [
            ('Astana Motors — лучшие авто Казахстана',
             'https://images.unsplash.com/photo-1492144534655-ae79c964c9d7?w=800&q=80',
             'https://example.com/ad1'),
            ('Kaspi — всё для вашей жизни',
             'https://images.unsplash.com/photo-1563013544-824ae1b704d3?w=800&q=80',
             'https://example.com/ad2'),
            ('Air Astana — летите с комфортом',
             'https://images.unsplash.com/photo-1436491865332-7a61a109cc05?w=800&q=80',
             'https://example.com/ad3'),
            ('Halyk Bank — ваш надёжный банк',
             'https://images.unsplash.com/photo-1601597111158-2fceff292cdc?w=800&q=80',
             'https://example.com/ad4'),
            ('KazMunayGas — энергия страны',
             'https://images.unsplash.com/photo-1567427017947-545c5f8d16ad?w=800&q=80',
             'https://example.com/ad5'),
            ('Choco.kz — скидки каждый день',
             'https://images.unsplash.com/photo-1607082348824-0a96f2a4b9da?w=800&q=80',
             'https://example.com/ad6'),
        ]
        for ad in ads:
            db.execute('INSERT INTO ads (title, image, link) VALUES (?, ?, ?)', ad)
        
        db.commit()
    db.close()

@app.route('/')
def index():
    latest_posts = query_db('SELECT p.*, c.name as cat_name, c.slug as cat_slug, c.color as cat_color FROM posts p JOIN categories c ON p.category_id = c.id ORDER BY p.created_at DESC LIMIT 4')
    all_posts = query_db('SELECT p.*, c.name as cat_name, c.slug as cat_slug, c.color as cat_color FROM posts p JOIN categories c ON p.category_id = c.id')
    random_posts = random.sample(list(all_posts), min(6, len(all_posts)))
    all_ads = query_db('SELECT * FROM ads')
    ads = random.sample(list(all_ads), min(4, len(all_ads)))
    categories = query_db('SELECT * FROM categories')
    return render_template('index.html', latest_posts=latest_posts, random_posts=random_posts, ads=ads, categories=categories)

@app.route('/all-news')
def all_news():
    posts = query_db('SELECT p.*, c.name as cat_name, c.slug as cat_slug, c.color as cat_color FROM posts p JOIN categories c ON p.category_id = c.id ORDER BY p.created_at DESC')
    all_ads = query_db('SELECT * FROM ads')
    ads = random.sample(list(all_ads), min(4, len(all_ads)))
    categories = query_db('SELECT * FROM categories')
    return render_template('all_news.html', posts=posts, ads=ads, categories=categories)

@app.route('/read-news/<int:post_id>')
def read_news(post_id):
    post = query_db('SELECT p.*, c.name as cat_name, c.slug as cat_slug, c.color as cat_color FROM posts p JOIN categories c ON p.category_id = c.id WHERE p.id = ?', [post_id], one=True)
    if not post:
        return redirect(url_for('index'))
    related = query_db('SELECT p.*, c.name as cat_name, c.slug as cat_slug, c.color as cat_color FROM posts p JOIN categories c ON p.category_id = c.id WHERE p.category_id = ? AND p.id != ? ORDER BY RANDOM() LIMIT 4', [post['category_id'], post_id])
    categories = query_db('SELECT * FROM categories')
    return render_template('read_news.html', post=post, related=related, categories=categories)

@app.route('/category/<slug>')
def news_by_category(slug):
    category = query_db('SELECT * FROM categories WHERE slug = ?', [slug], one=True)
    if not category:
        return redirect(url_for('index'))
    posts = query_db('SELECT p.*, c.name as cat_name, c.slug as cat_slug, c.color as cat_color FROM posts p JOIN categories c ON p.category_id = c.id WHERE c.slug = ? ORDER BY p.created_at DESC', [slug])
    categories = query_db('SELECT * FROM categories')
    return render_template('news_by_category.html', posts=posts, category=category, categories=categories)

@app.route('/search')
def search():
    categories = query_db('SELECT * FROM categories')
    return render_template('search.html', categories=categories)

@app.route('/search-results')
def search_results():
    query = request.args.get('q', '').strip()
    categories = query_db('SELECT * FROM categories')
    posts = []
    if query:
        posts = query_db('SELECT p.*, c.name as cat_name, c.slug as cat_slug, c.color as cat_color FROM posts p JOIN categories c ON p.category_id = c.id WHERE p.title LIKE ? OR p.content LIKE ? OR p.excerpt LIKE ? ORDER BY p.created_at DESC', [f'%{query}%', f'%{query}%', f'%{query}%'])
    return render_template('search_results.html', posts=posts, query=query, categories=categories)

# ============ ADMIN ============

@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    error = None
    if request.method == 'POST':
        if request.form['login'] == ADMIN_LOGIN and request.form['password'] == ADMIN_PASSWORD:
            session['admin'] = True
            return redirect(url_for('admin_dashboard'))
        error = 'Неверный логин или пароль'
    return render_template('admin/login.html', error=error)

@app.route('/admin/logout')
def admin_logout():
    session.pop('admin', None)
    return redirect(url_for('admin_login'))

@app.route('/admin')
@admin_required
def admin_dashboard():
    posts_count = query_db('SELECT COUNT(*) as c FROM posts', one=True)['c']
    ads_count = query_db('SELECT COUNT(*) as c FROM ads', one=True)['c']
    cats_count = query_db('SELECT COUNT(*) as c FROM categories', one=True)['c']
    recent_posts = query_db('SELECT p.*, c.name as cat_name FROM posts p JOIN categories c ON p.category_id=c.id ORDER BY p.created_at DESC LIMIT 5')
    return render_template('admin/dashboard.html', posts_count=posts_count, ads_count=ads_count, cats_count=cats_count, recent_posts=recent_posts)

# --- POSTS ---
@app.route('/admin/posts')
@admin_required
def admin_posts():
    posts = query_db('SELECT p.*, c.name as cat_name FROM posts p JOIN categories c ON p.category_id=c.id ORDER BY p.created_at DESC')
    return render_template('admin/posts.html', posts=posts)

@app.route('/admin/posts/add', methods=['GET', 'POST'])
@admin_required
def admin_add_post():
    categories = query_db('SELECT * FROM categories')
    if request.method == 'POST':
        title = request.form['title'].strip()
        content = request.form['content'].strip()
        excerpt = request.form['excerpt'].strip()
        category_id = request.form['category_id']
        image = request.form['image'].strip()
        if not excerpt:
            excerpt = content[:120] + '...'
        db = get_db()
        db.execute('INSERT INTO posts (title, content, excerpt, category_id, image) VALUES (?, ?, ?, ?, ?)',
                   [title, content, excerpt, category_id, image])
        db.commit()
        flash('Новость успешно добавлена!', 'success')
        return redirect(url_for('admin_posts'))
    return render_template('admin/post_form.html', categories=categories, post=None)

@app.route('/admin/posts/edit/<int:post_id>', methods=['GET', 'POST'])
@admin_required
def admin_edit_post(post_id):
    post = query_db('SELECT * FROM posts WHERE id=?', [post_id], one=True)
    categories = query_db('SELECT * FROM categories')
    if not post:
        return redirect(url_for('admin_posts'))
    if request.method == 'POST':
        title = request.form['title'].strip()
        content = request.form['content'].strip()
        excerpt = request.form['excerpt'].strip()
        category_id = request.form['category_id']
        image = request.form['image'].strip()
        db = get_db()
        db.execute('UPDATE posts SET title=?, content=?, excerpt=?, category_id=?, image=? WHERE id=?',
                   [title, content, excerpt, category_id, image, post_id])
        db.commit()
        flash('Новость обновлена!', 'success')
        return redirect(url_for('admin_posts'))
    return render_template('admin/post_form.html', categories=categories, post=post)

@app.route('/admin/posts/delete/<int:post_id>', methods=['POST'])
@admin_required
def admin_delete_post(post_id):
    db = get_db()
    db.execute('DELETE FROM posts WHERE id=?', [post_id])
    db.commit()
    flash('Новость удалена.', 'info')
    return redirect(url_for('admin_posts'))

# --- ADS ---
@app.route('/admin/ads')
@admin_required
def admin_ads():
    ads = query_db('SELECT * FROM ads ORDER BY created_at DESC')
    return render_template('admin/ads.html', ads=ads)

@app.route('/admin/ads/add', methods=['GET', 'POST'])
@admin_required
def admin_add_ad():
    if request.method == 'POST':
        title = request.form['title'].strip()
        image = request.form['image'].strip()
        link = request.form['link'].strip()
        db = get_db()
        db.execute('INSERT INTO ads (title, image, link) VALUES (?, ?, ?)', [title, image, link])
        db.commit()
        flash('Реклама добавлена!', 'success')
        return redirect(url_for('admin_ads'))
    return render_template('admin/ad_form.html', ad=None)

@app.route('/admin/ads/edit/<int:ad_id>', methods=['GET', 'POST'])
@admin_required
def admin_edit_ad(ad_id):
    ad = query_db('SELECT * FROM ads WHERE id=?', [ad_id], one=True)
    if not ad:
        return redirect(url_for('admin_ads'))
    if request.method == 'POST':
        title = request.form['title'].strip()
        image = request.form['image'].strip()
        link = request.form['link'].strip()
        db = get_db()
        db.execute('UPDATE ads SET title=?, image=?, link=? WHERE id=?', [title, image, link, ad_id])
        db.commit()
        flash('Реклама обновлена!', 'success')
        return redirect(url_for('admin_ads'))
    return render_template('admin/ad_form.html', ad=ad)

@app.route('/admin/ads/delete/<int:ad_id>', methods=['POST'])
@admin_required
def admin_delete_ad(ad_id):
    db = get_db()
    db.execute('DELETE FROM ads WHERE id=?', [ad_id])
    db.commit()
    flash('Реклама удалена.', 'info')
    return redirect(url_for('admin_ads'))


if __name__ == '__main__':
    init_db()
    app.run(debug=True)
