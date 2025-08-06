from flask import Flask, render_template, request, jsonify, session, redirect, url_for, send_from_directory
import os
import json
import hashlib
import secrets
from datetime import datetime, timedelta

app = Flask(__name__)

# Set secret key for sessions
app.secret_key = os.environ.get('SECRET_KEY', 'your-secret-key-change-in-production')

# In-memory storage for demo (use database in production)
users_db = {}
sessions_db = {}

# Configuration
app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(hours=24)

def hash_password(password):
    """Hash password using SHA-256"""
    return hashlib.sha256(password.encode()).hexdigest()

def generate_session_token():
    """Generate a secure session token"""
    return secrets.token_urlsafe(32)

def validate_email(email):
    """Basic email validation"""
    import re
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def validate_password_strength(password):
    """Validate password strength"""
    if len(password) < 8:
        return False, "Password must be at least 8 characters long"
    
    has_upper = any(c.isupper() for c in password)
    has_lower = any(c.islower() for c in password)
    has_digit = any(c.isdigit() for c in password)
    
    strength_score = sum([has_upper, has_lower, has_digit, len(password) >= 12])
    
    if strength_score < 2:
        return False, "Password is too weak"
    
    return True, "Password is strong enough"

def is_authenticated():
    """Check if user is authenticated"""
    if 'session_token' in session:
        token = session['session_token']
        return token in sessions_db and sessions_db[token]['expires'] > datetime.now()
    return False

def get_current_user():
    """Get current authenticated user"""
    if is_authenticated():
        token = session['session_token']
        return sessions_db[token]['user']
    return None

# Routes
@app.route('/')
def index():
    """Landing page"""
    return render_template('index.html')

@app.route('/login')
def login_page():
    """Login page"""
    if is_authenticated():
        return redirect(url_for('dashboard'))
    return render_template('login.html')

@app.route('/signup')
def signup_page():
    """Signup page"""
    if is_authenticated():
        return redirect(url_for('dashboard'))
    return render_template('signup.html')

@app.route('/dashboard')
def dashboard():
    """Dashboard page - requires authentication"""
    if not is_authenticated():
        return redirect(url_for('login_page'))
    
    user = get_current_user()
    return render_template('dashboard.html', user=user)

# API Routes
@app.route('/api/signup', methods=['POST'])
def api_signup():
    """Handle user signup"""
    try:
        data = request.get_json()
        print(f"Signup data received: {data}")  # Debug log
        
        # Validate required fields
        required_fields = ['firstName', 'lastName', 'email', 'password']
        for field in required_fields:
            if not data.get(field):
                print(f"Missing field: {field}")  # Debug log
                return jsonify({
                    'success': False,
                    'message': f'{field} is required'
                }), 400
        
        first_name = data['firstName'].strip()
        last_name = data['lastName'].strip()
        email = data['email'].strip().lower()
        password = data['password']
        
        # Validate email format
        if not validate_email(email):
            return jsonify({
                'success': False,
                'message': 'Please enter a valid email address'
            }), 400
        
        # Check if user already exists
        if email in users_db:
            return jsonify({
                'success': False,
                'message': 'An account with this email already exists'
            }), 400
        
        # Validate password strength
        is_strong, message = validate_password_strength(password)
        if not is_strong:
            return jsonify({
                'success': False,
                'message': message
            }), 400
        
        # Create new user
        users_db[email] = {
            'firstName': first_name,
            'lastName': last_name,
            'email': email,
            'password': hash_password(password),
            'createdAt': datetime.now().isoformat(),
            'lastLogin': None
        }
        
        return jsonify({
            'success': True,
            'message': 'Account created successfully! Please sign in to continue.'
        }), 201
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': 'Failed to create account. Please try again.'
        }), 500

@app.route('/api/login', methods=['POST'])
def api_login():
    """Handle user login"""
    try:
        data = request.get_json()
        print(f"Login data received: {data}")  # Debug log
        
        email = data.get('email', '').strip().lower()
        password = data.get('password', '')
        remember = data.get('remember', False)
        print(f"Login attempt for email: {email}")  # Debug log
        
        # Validate input
        if not email or not password:
            return jsonify({
                'success': False,
                'message': 'Email and password are required'
            }), 400
        
        # Check if user exists and password is correct
        if email not in users_db or users_db[email]['password'] != hash_password(password):
            return jsonify({
                'success': False,
                'message': 'Invalid email or password'
            }), 401
        
        # Create session
        session_token = generate_session_token()
        expires = datetime.now() + (timedelta(days=30) if remember else timedelta(hours=24))
        
        sessions_db[session_token] = {
            'user': users_db[email],
            'expires': expires,
            'createdAt': datetime.now()
        }
        
        # Update last login
        users_db[email]['lastLogin'] = datetime.now().isoformat()
        
        # Set session
        session['session_token'] = session_token
        session.permanent = remember
        
        return jsonify({
            'success': True,
            'message': 'Login successful!',
            'user': {
                'firstName': users_db[email]['firstName'],
                'lastName': users_db[email]['lastName'],
                'email': users_db[email]['email']
            }
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': 'Login failed. Please try again.'
        }), 500

@app.route('/api/logout', methods=['POST'])
def api_logout():
    """Handle user logout"""
    try:
        if 'session_token' in session:
            token = session['session_token']
            # Remove session from database
            if token in sessions_db:
                del sessions_db[token]
            # Clear session
            session.clear()
        
        return jsonify({
            'success': True,
            'message': 'Logged out successfully'
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': 'Logout failed'
        }), 500

@app.route('/api/user', methods=['GET'])
def api_user():
    """Get current user information"""
    if not is_authenticated():
        return jsonify({
            'success': False,
            'message': 'Not authenticated'
        }), 401
    
    user = get_current_user()
    if user:
        return jsonify({
            'success': True,
            'user': {
                'firstName': user['firstName'],
                'lastName': user['lastName'],
                'email': user['email'],
                'lastLogin': user['lastLogin']
            }
        }), 200
    else:
        return jsonify({
            'success': False,
            'message': 'User not found'
        }), 404

@app.route('/api/health', methods=['GET'])
def api_health():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'users_count': len(users_db),
        'active_sessions': len([s for s in sessions_db.values() if s['expires'] > datetime.now()])
    }), 200

# Static file routes
@app.route('/styles/<path:filename>')
def serve_styles(filename):
    """Serve CSS files"""
    return send_from_directory('styles', filename)

@app.route('/scripts/<path:filename>')
def serve_scripts(filename):
    """Serve JavaScript files"""
    return send_from_directory('scripts', filename)

@app.route('/assets/<path:filename>')
def serve_assets(filename):
    """Serve asset files"""
    return send_from_directory('assets', filename)

# Error handlers
@app.errorhandler(404)
def page_not_found(error):
    return render_template('index.html'), 404

@app.errorhandler(500)
def internal_server_error(error):
    return jsonify({
        'success': False,
        'message': 'Internal server error'
    }), 500

# Template and static directory configuration
app.template_folder = '.'
app.static_folder = '.'

if __name__ == '__main__':
    # Create some demo users for testing
    users_db['demo@example.com'] = {
        'firstName': 'Demo',
        'lastName': 'User',
        'email': 'demo@example.com',
        'password': hash_password('password123'),
        'createdAt': datetime.now().isoformat(),
        'lastLogin': None
    }
    
    print("AI Interview Assistant Backend Starting...")
    print("Demo user: demo@example.com / password123")
    print("Server running on http://0.0.0.0:5000")
    
    app.run(host='0.0.0.0', port=5000, debug=True)