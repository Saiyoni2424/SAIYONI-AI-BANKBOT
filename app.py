
from flask import Flask, render_template, request, redirect, url_for, session, jsonify, Response
import requests
import csv
import json
import os
from time import sleep
from datetime import datetime
import sqlite3
from flask_bcrypt import Bcrypt
from flask_cors import CORS

app = Flask(__name__)

# --- Accuracy Tracking ---
total_queries = 0
banking_replies = 0

def print_accuracy():
    accuracy = (banking_replies / total_queries) * 100 if total_queries > 0 else 0
    print(f"[Chatbot Overall Accuracy] Banking replies: {banking_replies}/{total_queries} ({accuracy:.2f}%)")

@app.route('/accuracy', methods=['GET'])
def accuracy():
    accuracy = (banking_replies / total_queries) * 100 if total_queries > 0 else 0
    return jsonify({
        "banking_replies": banking_replies,
        "total_queries": total_queries,
        "accuracy_percent": round(accuracy, 2)
    })
import time
import difflib

app = Flask(__name__)
CHAT_DIR = os.path.join(os.path.dirname(__file__), 'dialogues')
os.makedirs(CHAT_DIR, exist_ok=True)
BANK_DATASET_PATH = os.path.join(os.path.dirname(__file__), 'bank_dataset.csv')

def get_dialogue_path(chat_id):
    return os.path.join(CHAT_DIR, f'dialogue_{chat_id}.json')

def list_chats():
    files = [f for f in os.listdir(CHAT_DIR) if f.startswith('dialogue_') and f.endswith('.json')]
    chats = []
    for f in sorted(files, reverse=True):
        chat_id = f.replace('dialogue_','').replace('.csv','')
        dt = datetime.fromtimestamp(os.path.getctime(os.path.join(CHAT_DIR, f)))
        chats.append({'id': chat_id, 'title': dt.strftime('%Y-%m-%d %H:%M'), 'file': f})
    return chats

# Read all messages from CSV

def read_dialogue(chat_id):
    path = get_dialogue_path(chat_id)
    messages = []
    if os.path.exists(path):
        with open(path, encoding='utf-8') as f:
            try:
                messages = json.load(f)
            except Exception:
                messages = []
    return messages

# Append a message to CSV

def append_message(chat_id, sender, text, intent=None):
    path = get_dialogue_path(chat_id)
    messages = []
    if os.path.exists(path):
        with open(path, encoding='utf-8') as f:
            try:
                messages = json.load(f)
            except Exception:
                messages = []
    messages.append({'sender': sender, 'text': text, 'intent': intent or ''})
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(messages, f, ensure_ascii=False, indent=2)


# --- Find best banking answer from CSV ---
def find_bank_answer(user_msg):
    best_score = 0
    best_row = None
    user_keywords = set(user_msg.lower().split())
    csv_path = os.path.join(os.path.dirname(__file__), 'banking_queries.csv')
    if os.path.exists(csv_path):
        with open(csv_path, encoding='utf-8') as f:
            for row in csv.DictReader(f):
                val = row.get('text', '').lower().strip()
                # Direct string match
                if user_msg.lower().replace('?', '').replace('.', '').replace(',', '').strip() == val.replace('?', '').replace('.', '').replace(',', '').strip():
                    best_row = row
                    best_score = 100
                    break
                # Substring match
                if user_msg.lower() in val or val in user_msg.lower():
                    best_row = row
                    best_score = 100
                # Fuzzy string match
                ratio = difflib.SequenceMatcher(None, user_msg.lower(), val).ratio()
                if ratio > 0.7 and ratio > best_score:
                    best_score = ratio
                    best_row = row
                # Keyword overlap
                val_keywords = set(val.replace('?', ' ').replace('.', ' ').replace(',', ' ').split())
                score = len(user_keywords & val_keywords)
                if score > best_score:
                    best_score = score
                    best_row = row
        if best_row and best_score > 0.7:
            # Use intent-based template for reply
            intent = best_row.get('intent', '').strip()
            account_type = best_row.get('account_type', '').strip()
            card_type = best_row.get('card_type', '').strip()
            loan_type = best_row.get('loan_type', '').strip()
            amount = best_row.get('amount', '').strip()
            account_number = best_row.get('account_number', '').strip()
            date = best_row.get('date', '').strip()
            day = best_row.get('day', '').strip()
            # Templates for each intent
            if intent == 'check_balance':
                if account_type:
                    return f"[Intent: check_balance] Your {account_type} account balance is ₹10,000."
                else:
                    return "[Intent: check_balance] Your current account balance is ₹10,000."
            elif intent == 'transfer_money':
                if amount and account_number:
                    return f"[Intent: transfer_money] Transferred {amount} to account {account_number} successfully."
                elif amount:
                    return f"[Intent: transfer_money] Transferred {amount} successfully."
                else:
                    return "[Intent: transfer_money] Your transfer has been completed."
            elif intent == 'account_info':
                if account_number:
                    return f"[Intent: account_info] Your account number is {account_number}."
                elif account_type:
                    return f"[Intent: account_info] Here are the details for your {account_type} account."
                else:
                    return "[Intent: account_info] Here are your account details."
            elif intent == 'get_branch_details':
                return "[Intent: get_branch_details] Here are the details of your nearest branch: Main Street, City Center."
            elif intent == 'get_interest_rate':
                if loan_type:
                    return f"[Intent: get_interest_rate] The current interest rate for {loan_type} is 8.5% per annum."
                else:
                    return "[Intent: get_interest_rate] The current interest rate is 7.5% per annum."
            elif intent == 'apply_loan':
                if loan_type:
                    return f"[Intent: apply_loan] You can apply for a {loan_type} by visiting your branch or using the online portal."
                else:
                    return "[Intent: apply_loan] You can apply for a loan by visiting your branch or using the online portal."
            elif intent == 'check_history':
                if date:
                    return f"[Intent: check_history] Here is your transaction history for {date}."
                elif day:
                    return f"[Intent: check_history] Here is your transaction history for {day}."
                else:
                    return "[Intent: check_history] Here is your recent transaction history."
            elif intent == 'create_account':
                if account_type:
                    return f"[Intent: create_account] You can open a new {account_type} by visiting your branch or applying online."
                else:
                    return "[Intent: create_account] You can open a new account by visiting your branch or applying online."
            elif intent == 'lost_card':
                if card_type:
                    return f"[Intent: lost_card] Your {card_type} has been blocked. Please contact customer service for a replacement."
                else:
                    return "[Intent: lost_card] Could you please specify if it is a credit card or debit card?"
            elif intent == 'apply_card':
                if card_type:
                    return f"[Intent: apply_card] You can apply for a new {card_type} by visiting your branch or using the online portal."
                else:
                    return "[Intent: apply_card] You can apply for a new card by visiting your branch or using the online portal."
            elif intent == 'close_account':
                if account_type:
                    return f"[Intent: close_account] Your {account_type} account has been closed successfully."
                else:
                    return "[Intent: close_account] Your account has been closed successfully."
            elif intent == 'greeting_hi':
                return "[Intent: greeting_hi] Hello! How can I assist you with your banking needs today?"
            elif intent == 'greeting_bye':
                return "[Intent: greeting_bye] Thank you for using BANK-BOT. Have a great day!"
            else:
                return best_row.get('text')
    return None


app.secret_key = 'supersecretkey'  # Change this in production
CORS(app, supports_credentials=True)
bcrypt = Bcrypt(app)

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

@app.route('/', methods=['GET'])
def chat():
    # Always start a new chat session
    chat_id = datetime.now().strftime('%Y%m%d%H%M%S')
    session['chat_id'] = chat_id
    messages = [{
        'sender': 'bot',
        'text': 'Welcome to AI-Chatbot! How can I assist you with your banking needs today?',
        'intent': 'welcome'
    }]
    chats = list_chats()
    return render_template('chat.html', messages=messages, typing=False, chats=chats, active_chat=chat_id)

@app.route('/chat/<chat_id>')
def chat_history(chat_id):
    session['chat_id'] = chat_id
    messages = read_dialogue(chat_id)
    chats = list_chats()
    return render_template('chat.html', messages=messages, typing=False, chats=chats, active_chat=chat_id)


@app.route('/send', methods=['POST'])
def send():
    chat_id = session.get('chat_id')
    if not chat_id:
        chat_id = datetime.now().strftime('%Y%m%d%H%M%S')
        session['chat_id'] = chat_id
    user_msg = request.form['message'].strip()
    global total_queries, banking_replies
    if user_msg:
        append_message(chat_id, 'user', user_msg)
        total_queries += 1
        # Use banking_queries.csv for reply
        bot_reply = find_bank_answer(user_msg)
        # Extract intent from reply if present
        detected_intent = None
        if bot_reply and bot_reply.startswith('[Intent:'):
            detected_intent = bot_reply.split(']')[0].replace('[Intent:', '').strip()
        if bot_reply:
            append_message(chat_id, 'bot', bot_reply, detected_intent if detected_intent else 'bank_csv')
            banking_replies += 1
        else:
            # Fallback generic banking response
            generic = (
                "I'm here to help with any banking questions—accounts, cards, loans, transactions, or digital banking. Could you please clarify your query or let me know what banking topic you'd like to discuss? 😊"
            )
            append_message(chat_id, 'bot', generic, 'bank_csv')
        print_accuracy()
    return redirect(url_for('chat_history', chat_id=chat_id))

@app.route('/delete_chat/<chat_id>', methods=['POST'])
def delete_chat(chat_id):
    path = get_dialogue_path(chat_id)
    if os.path.exists(path):
        os.remove(path)
    return redirect(url_for('chat'))

def stream_response(text):
    # Split into sentences for streaming
    import re
    sentences = re.split(r'(?<=[.!?]) +', text)
    for sentence in sentences:
        if sentence.strip():
            yield sentence.strip() + ' '
            time.sleep(0.4)  # Simulate typing delay

@app.route('/chatbot', methods=['POST'])
def chatbot():

    user_msg = request.json.get('message', '').lower()
    answer = None
    best_score = 0
    best_row = None
    user_keywords = set(user_msg.split())
    # --- Only use bank_dataset.csv for matching ---
    if os.path.exists('bank_dataset.csv'):
        with open('bank_dataset.csv', encoding='utf-8') as f:
            for row in csv.DictReader(f):
                for col in ['question', 'instruction', 'response', 'answer']:
                    val = row.get(col)
                    if not val:
                        continue
                    val_lower = val.lower().strip()
                    # Direct string match (ignoring punctuation)
                    if user_msg.replace('?', '').replace('.', '').replace(',', '').strip() == val_lower.replace('?', '').replace('.', '').replace(',', '').strip():
                        best_row = row
                        best_score = 100
                        break
                    # Substring match (either way)
                    if user_msg in val_lower or val_lower in user_msg:
                        best_row = row
                        best_score = 100
                    # Fuzzy string match
                    ratio = difflib.SequenceMatcher(None, user_msg, val_lower).ratio()
                    if ratio > 0.7 and ratio > best_score:
                        best_score = ratio
                        best_row = row
                    # Keyword overlap
                    val_keywords = set(val_lower.replace('?', ' ').replace('.', ' ').replace(',', ' ').split())
                    score = len(user_keywords & val_keywords)
                    if score > best_score:
                        best_score = score
                        best_row = row
            if best_row and best_score > 0.7:
                answer = best_row.get('answer') or best_row.get('response')
                return Response(stream_response(answer), mimetype='text/plain')
        # --- Always generate banking-specific answer for bank-related keywords ---
        if any(kw in user_msg for kw in ['account', 'card', 'loan', 'transaction', 'transfer', 'deposit', 'withdrawal', 'balance', 'branch', 'ifsc', 'sort code', 'internet banking', 'atm', 'cashback', 'rewards', 'emi', 'investment', 'charges', 'neft', 'rtgs', 'imps']):
            # ...existing code for generic banking responses...
            if 'card' in user_msg:
                generic = (
                    "You can manage your bank cards by logging into your online banking portal or mobile app. "
                    "There, you can view card details, block lost cards, or request a new card. If you need help with a specific card service, let me know!"
                )
            elif 'loan' in user_msg:
                generic = (
                    "For loan information, check your loan account in the banking app or website. To apply for a new loan, visit your branch or use the online application feature. Let me know if you need details about loan types, eligibility, or repayment!"
                )
            elif 'account' in user_msg:
                generic = (
                    "Access your account details by logging into your bank's online portal or mobile app. If you need help with account opening, balance, or statements, just ask!"
                )
            elif 'transaction' in user_msg or 'transfer' in user_msg:
                generic = (
                    "To view or make transactions, use your bank's app or website. For money transfers, options like NEFT, RTGS, and IMPS are available. Let me know if you need help with a specific transaction!"
                )
            elif 'deposit' in user_msg:
                generic = (
                    "A deposit can be made at your branch, ATM, or via online transfer. For fixed deposits, you can open one online or at your branch for a fixed period and interest rate."
                )
            elif 'withdrawal' in user_msg:
                generic = (
                    "Withdrawals can be made at ATMs, branches, or by transferring funds online. If you need help with a specific withdrawal, let me know!"
                )
            elif 'balance' in user_msg:
                generic = (
                    "You can check your account balance via your bank's app, website, or ATM. If you need a mini statement or transaction history, just ask!"
                )
            elif 'branch' in user_msg:
                generic = (
                    "To find your branch details, check your passbook, account statement, or bank website. You can also search for branch IFSC or address online."
                )
            elif 'ifsc' in user_msg or 'sort code' in user_msg:
                generic = (
                    "IFSC (India) or Sort Code (UK) are used for identifying bank branches for transfers. You can find these on your cheque book, passbook, or bank website."
                )
            elif 'internet banking' in user_msg:
                generic = (
                    "Internet banking allows you to manage your accounts, pay bills, and transfer funds online. Register via your bank's website or app to get started."
                )
            elif 'atm' in user_msg:
                generic = (
                    "ATMs allow you to withdraw cash, check balances, and more. If you have issues with your ATM card, let me know!"
                )
            elif 'cashback' in user_msg or 'rewards' in user_msg:
                generic = (
                    "Cashback and rewards are offered on certain cards and transactions. Check your bank's app or website for your current points and offers."
                )
            elif 'emi' in user_msg:
                generic = (
                    "EMI stands for Equated Monthly Installment, used for loan repayments. You can view your EMI schedule in your loan account online."
                )
            elif 'investment' in user_msg:
                generic = (
                    "Banks offer various investment options like FDs, mutual funds, and more. You can explore and invest via your bank's app or website."
                )
            elif 'charges' in user_msg:
                generic = (
                    "Bank charges may apply for services like ATM withdrawals, SMS alerts, or minimum balance. Check your bank's website for a detailed fee schedule."
                )
            elif 'neft' in user_msg:
                generic = (
                    "NEFT (National Electronic Funds Transfer) is used for electronic money transfers between banks in India. You can initiate NEFT via your bank's app or website."
                )
            elif 'rtgs' in user_msg:
                generic = (
                    "RTGS (Real Time Gross Settlement) is used for large value money transfers, processed in real-time. Use your bank's app or website to initiate RTGS."
                )
            elif 'imps' in user_msg:
                generic = (
                    "IMPS (Immediate Payment Service) enables instant money transfer through mobile or online banking 24x7."
                )
            else:
                generic = (
                    "I'm here to help with any banking questions—accounts, cards, loans, transactions, or digital banking. Could you please clarify your query or let me know what banking topic you'd like to discuss? 😊"
                )
            return Response(stream_response(generic), mimetype='text/plain')
        # Non-banking queries: friendly fallback
        if any(greet in user_msg for greet in ['hey', 'hello', 'hi', 'greetings']):
            generic = (
                "Hello! 👋 Welcome to BANK-BOT. How can I assist you with your banking needs today?"
            )
        else:
            generic = (
                "I'm here to help with any banking questions—accounts, cards, loans, transactions, or digital banking. Could you please clarify your query or let me know what banking topic you'd like to discuss? 😊"
            )

    return Response(stream_response(generic), mimetype='text/plain')

# --- Ensure Flask app runs when script is executed ---
if __name__ == '__main__':
    print('Starting Flask app...')
    print_accuracy()
    app.run(debug=True)
