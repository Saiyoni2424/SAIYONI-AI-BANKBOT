
from flask import Flask, request, jsonify, session
from flask_cors import CORS
from flask_bcrypt import Bcrypt
import sqlite3

app = Flask(__name__)
app.secret_key = 'supersecretkey'  # Change this in production
CORS(app, supports_credentials=True)
bcrypt = Bcrypt(app)

# --- Health Check / Default Route ---
@app.route('/', methods=['GET'])
def home():
    return jsonify({'message': 'BANK-BOT API is running.'}), 200

# --- Database Setup ---
def get_db():
    conn = sqlite3.connect('users.db')
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_db() as db:
        db.execute('''CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )''')
init_db()

# --- Signup Endpoint ---
@app.route('/signup', methods=['POST'])
def signup():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    if not username or not password:
        return jsonify({'message': 'Username and password required'}), 400
    hashed = bcrypt.generate_password_hash(password).decode('utf-8')
    try:
        with get_db() as db:
            db.execute('INSERT INTO users (username, password) VALUES (?, ?)', (username, hashed))
        return jsonify({'message': 'Signup successful'}), 201
    except sqlite3.IntegrityError:
        return jsonify({'message': 'Username already exists'}), 409

# --- Login Endpoint ---
@app.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    if not username or not password:
        return jsonify({'message': 'Username and password required'}), 400
    with get_db() as db:
        user = db.execute('SELECT * FROM users WHERE username = ?', (username,)).fetchone()
        if not user:
            return jsonify({'message': 'Please sign up first'}), 404
        if not bcrypt.check_password_hash(user['password'], password):
            return jsonify({'message': 'Incorrect password'}), 401
        session['user'] = username
        return jsonify({'message': 'Login successful'}), 200

# --- Main ---
if __name__ == '__main__':
    app.run(debug=True)
