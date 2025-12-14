from flask import Flask, render_template, request, redirect, url_for, session, flash # pyright: ignore[reportMissingImports]
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash # pyright: ignore[reportMissingImports]

app = Flask(__name__)
app.secret_key = 'your_secret_key_here'  # غيرها بمفتاح سري قوي في الإنتاج

# دالة للاتصال بقاعدة البيانات
def get_db_connection():
    conn = sqlite3.connect('users.db')
    conn.row_factory = sqlite3.Row
    return conn

# إنشاء قاعدة البيانات والجدول إذا لم يكن موجود
def init_db():
    conn = get_db_connection()
    conn.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    ''')
    conn.commit()
    conn.close()

# استدعاء إنشاء قاعدة البيانات عند تشغيل التطبيق
init_db()

@app.route('/')
def home():
    if 'username' in session:
        return f'مرحبا {session["username"]}! <a href="/logout">تسجيل الخروج</a>'
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        conn = get_db_connection()
        user = conn.execute('SELECT * FROM users WHERE username = ?', (username,)).fetchone()
        conn.close()
        
        if user and check_password_hash(user['password'], password):
            session['username'] = username
            return redirect(url_for('home'))
        else:
            flash('اسم المستخدم أو كلمة المرور خطأ!')
    
    return render_template('login.html')

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        if len(password) < 6:
            flash('كلمة المرور يجب أن تكون 6 أحرف على الأقل!')
            return redirect(url_for('signup'))
        
        hashed_password = generate_password_hash(password)
        
        conn = get_db_connection()
        try:
            conn.execute('INSERT INTO users (username, password) VALUES (?, ?)', (username, hashed_password))
            conn.commit()
            flash('تم التسجيل بنجاح! يمكنك تسجيل الدخول الآن.')
            return redirect(url_for('login'))
        except sqlite3.IntegrityError:
            flash('اسم المستخدم موجود بالفعل!')
        finally:
            conn.close()
    
    return render_template('signup.html')

@app.route('/logout')
def logout():
    session.pop('username', None)
    return redirect(url_for('login'))

if __name__ == '__main__':
    app.run(debug=True)
