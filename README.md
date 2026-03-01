# QazNews — Новостной портал

## 🚀 КАК ЗАПУСТИТЬ

### Windows:
1. Установи Python: https://python.org (поставь галочку "Add to PATH")
2. Дважды кликни на **start.bat**
3. Открой браузер: http://127.0.0.1:5000

### Mac / Linux:
```
bash start.sh
```
Открой: http://127.0.0.1:5000

### Вручную:
```
pip install flask
python app.py
```

---

## 🔑 АДМИН-ПАНЕЛЬ

URL: http://127.0.0.1:5000/admin

Логин: admin
Пароль: admin123

В админке можно:
- Добавлять / редактировать / удалять новости
- Добавлять / редактировать / удалять рекламу

---

## Деплой на PythonAnywhere

1. Загрузи папку на pythonanywhere.com
2. Web → Add new web app → Manual config → Python 3.10
3. В WSGI-файле:

import sys
sys.path.insert(0, '/home/USERNAME/qaznews')
from app import app as application, init_db
init_db()

4. Reload → готово
