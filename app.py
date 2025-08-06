
from flask import Flask, render_template, request, redirect, url_for, session, jsonify
import os
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'your-secret-key-change-this-in-production'

# In-memory user storage (replace with database in production)
users = {}

@app.route('/')
def index():
    """Landing page"""
    return render_template('index.html')

@app.route('/signup')
def signup_page():
    """Render signup page"""
    return render_template('signup.html')

@app.route('/login')
def login_page():
    """Render login page"""
    return render_template('login.html')

@app.route('/dashboard')
def dashboard():
    """Render dashboard page - requires authentication"""
    if 'user_email' not in session:
        return redirect(url_for('login_page'))
    
    user_data = users.get(session['user_email'])
    return render_template('dashboard.html', user=user_data)

@app.route('/api/signup', methods=['POST'])
def api_signup():
    """Handle signup API requests"""
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['firstName', 'lastName', 'email', 'password']
        for field in required_fields:
            if not data.get(field):
                return jsonify({'error': f'{field} is required'}), 400
        
        email = data['email'].lower().strip()
        
        # Check if user already exists
        if email in users:
            return jsonify({'error': 'User already exists'}), 400
        
        # Create new user
        users[email] = {
            'firstName': data['firstName'],
            'lastName': data['lastName'],
            'email': email,
            'password': data['password'],  # In production, hash this password
            'created_at': datetime.now().isoformat()
        }
        
        return jsonify({'message': 'Account created successfully'}), 201
        
    except Exception as e:
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/api/login', methods=['POST'])
def api_login():
    """Handle login API requests"""
    try:
        data = request.get_json()
        
        email = data.get('email', '').lower().strip()
        password = data.get('password', '')
        
        if not email or not password:
            return jsonify({'error': 'Email and password are required'}), 400
        
        # Check user credentials
        user = users.get(email)
        if not user or user['password'] != password:
            return jsonify({'error': 'Invalid email or password'}), 401
        
        # Create session
        session['user_email'] = email
        session['user_name'] = f"{user['firstName']} {user['lastName']}"
        
        return jsonify({
            'message': 'Login successful',
            'user': {
                'email': email,
                'name': session['user_name']
            }
        }), 200
        
    except Exception as e:
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/api/logout', methods=['POST'])
def api_logout():
    """Handle logout requests"""
    session.clear()
    return jsonify({'message': 'Logged out successfully'}), 200

@app.route('/api/user', methods=['GET'])
def api_user():
    """Get current user information"""
    if 'user_email' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    user_data = users.get(session['user_email'])
    if not user_data:
        return jsonify({'error': 'User not found'}), 404
    
    return jsonify({
        'email': user_data['email'],
        'firstName': user_data['firstName'],
        'lastName': user_data['lastName'],
        'name': f"{user_data['firstName']} {user_data['lastName']}"
    }), 200

# Error handlers
@app.errorhandler(404)
def not_found(error):
    return render_template('index.html'), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Internal server error'}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
