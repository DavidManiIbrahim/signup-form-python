from flask import Flask, request, jsonify, send_from_directory
import json
import os

app = Flask(__name__, static_folder='.')

# User data storage file
USERS_FILE = 'users.json'

def load_users():
    if os.path.exists(USERS_FILE):
        with open(USERS_FILE, 'r') as f:
            return json.load(f)
    return {}

def save_users(users):
    with open(USERS_FILE, 'w') as f:
        json.dump(users, f, indent=4)

@app.route('/')
def index():
    return send_from_directory('.', 'index.html')

@app.route('/login')
def login_page():
    return send_from_directory('.', 'login.html')

@app.route('/signup')
def signup_page():
    return send_from_directory('.', 'index.html')

@app.route('/dashboard')
def dashboard_page():
    return send_from_directory('.', 'dashboard.html')

@app.route('/signup', methods=['POST'])
def signup():
    data = request.get_json()
    
    username = data.get('username')
    email = data.get('email')
    password = data.get('password')
    
    # Validation
    if not username or not email or not password:
        return jsonify({'error': 'All fields are required'}), 400
    
    if len(password) < 6:
        return jsonify({'error': 'Password must be at least 6 characters'}), 400
    
    # Load existing users
    users = load_users()
    
    # Check if username or email already exists
    for user in users.values():
        if user['username'] == username:
            return jsonify({'error': 'Username already exists'}), 400
        if user['email'] == email:
            return jsonify({'error': 'Email already exists'}), 400
    
    # Create new user
    user_id = str(len(users) + 1)
    users[user_id] = {
        'username': username,
        'email': email,
        'password': password  # In production, hash the password!
    }
    
    save_users(users)
    
    return jsonify({
        'message': 'Account created successfully!',
        'user': {
            'user_id': user_id,
            'username': username,
            'email': email
        }
    }), 201

@app.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    
    email = data.get('email')
    password = data.get('password')
    
    if not email or not password:
        return jsonify({'error': 'Email and password are required'}), 400
    
    users = load_users()
    
    for user_id, user in users.items():
        if user['email'] == email and user['password'] == password:
            return jsonify({
                'message': 'Login successful!',
                'user': {
                    'id': user_id,
                    'username': user['username'],
                    'email': user['email']
                }
            }), 200
    
    return jsonify({'error': 'Invalid email or password'}), 401

if __name__ == '__main__':
    print("Server running at http://127.0.0.1:5000")
    app.run(debug=True)