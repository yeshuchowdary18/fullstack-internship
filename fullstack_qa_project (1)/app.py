import sqlite3
from flask import Flask, render_template, request, redirect, url_for, flash, session, g
from werkzeug.security import generate_password_hash, check_password_hash
import os
from pathlib import Path

DATABASE = os.path.join(os.path.abspath(os.path.dirname(__file__)), 'qa.db')

def get_db():
    db = getattr(g, '_database', None)
    if db is None:
        db = g._database = sqlite3.connect(DATABASE)
        db.row_factory = sqlite3.Row
    return db

def query_db(query, args=(), one=False):
    cur = get_db().execute(query, args)
    rv = cur.fetchall()
    cur.close()
    return (rv[0] if rv else None) if one else rv

def init_db():
    db = get_db()
    with open('schema.sql', 'r') as f:
        db.executescript(f.read())
    db.commit()

app = Flask(__name__)
app.secret_key = 'replace_this_with_a_random_secret_in_prod'

@app.teardown_appcontext
def close_connection(exception):
    db = getattr(g, '_database', None)
    if db is not None:
        db.close()

@app.cli.command('init-db')
def initdb_command():
    """Initialize the database."""
    init_db()
    print('Initialized the database.')

@app.route('/')
def index():
    questions = query_db('SELECT q.id, q.title, q.body, q.created_at, u.username, COUNT(a.id) as answers_count FROM questions q LEFT JOIN users u ON q.user_id=u.id LEFT JOIN answers a ON a.question_id=q.id GROUP BY q.id ORDER BY q.created_at DESC')
    return render_template('index.html', questions=questions)

@app.route('/register', methods=['GET','POST'])
def register():
    if request.method == 'POST':
        username = request.form['username'].strip()
        password = request.form['password']
        if not username or not password:
            flash('Fill both fields')
            return redirect(url_for('register'))
        existing = query_db('SELECT id FROM users WHERE username=?', (username,), one=True)
        if existing:
            flash('Username already taken')
            return redirect(url_for('register'))
        db = get_db()
        db.execute('INSERT INTO users (username, password_hash) VALUES (?, ?)', (username, generate_password_hash(password)))
        db.commit()
        flash('Registered successfully — please login')
        return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        username = request.form['username'].strip()
        password = request.form['password']
        user = query_db('SELECT * FROM users WHERE username=?', (username,), one=True)
        if user and check_password_hash(user['password_hash'], password):
            session.clear()
            session['user_id'] = user['id']
            session['username'] = user['username']
            flash('Logged in successfully')
            return redirect(url_for('index'))
        flash('Invalid credentials')
        return redirect(url_for('login'))
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('Logged out')
    return redirect(url_for('index'))

def login_required(func):
    from functools import wraps
    @wraps(func)
    def wrapper(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please login first')
            return redirect(url_for('login'))
        return func(*args, **kwargs)
    return wrapper

@app.route('/ask', methods=['GET','POST'])
@login_required
def ask():
    if request.method == 'POST':
        title = request.form['title'].strip()
        body = request.form['body'].strip()
        if not title:
            flash('Title required')
            return redirect(url_for('ask'))
        db = get_db()
        db.execute('INSERT INTO questions (user_id, title, body) VALUES (?, ?, ?)', (session['user_id'], title, body))
        db.commit()
        flash('Question posted')
        return redirect(url_for('index'))
    return render_template('ask.html')

@app.route('/question/<int:q_id>', methods=['GET','POST'])
def question(q_id):
    q = query_db('SELECT q.*, u.username FROM questions q LEFT JOIN users u ON q.user_id=u.id WHERE q.id=?', (q_id,), one=True)
    if not q:
        flash('Question not found')
        return redirect(url_for('index'))
    if request.method == 'POST':
        if 'user_id' not in session:
            flash('Login to answer')
            return redirect(url_for('login'))
        body = request.form['body'].strip()
        if not body:
            flash('Answer cannot be empty')
        else:
            db = get_db()
            db.execute('INSERT INTO answers (question_id, user_id, body) VALUES (?, ?, ?)', (q_id, session['user_id'], body))
            db.commit()
            flash('Answer posted')
        return redirect(url_for('question', q_id=q_id))
    answers = query_db('SELECT a.*, u.username FROM answers a LEFT JOIN users u ON a.user_id=u.id WHERE a.question_id=? ORDER BY a.created_at DESC', (q_id,))
    return render_template('question.html', question=q, answers=answers)

if __name__ == '__main__':
    # Auto-init DB if not present
    if not Path(DATABASE).exists():
        with app.app_context():
            init_db()
            print('Database created at', DATABASE)
    app.run(debug=True)
