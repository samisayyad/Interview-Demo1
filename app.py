
from flask import Flask, render_template, request, jsonify, session, redirect, url_for, send_from_directory
import hashlib
import secrets
from datetime import datetime, timedelta

# Create Flask app
app = Flask(__name__)

# Secret key for sessions (change this in production)
app.secret_key = 'your-secret-key-change-in-production'

# Simple in-memory storage for users (use database in production)
users = {}
user_sessions = {}

# Helper Functions

def hash_password(password):
    """Convert password to hash for security"""
    return hashlib.sha256(password.encode()).hexdigest()

def create_session_token():
    """Create a random session token"""
    return secrets.token_urlsafe(32)

def is_valid_email(email):
    """Check if email format is valid"""
    return '@' in email and '.' in email

def is_user_logged_in():
    """Check if user is currently logged in"""
    if 'session_token' in session:
        token = session['session_token']
        if token in user_sessions:
            # Check if session hasn't expired
            if user_sessions[token]['expires'] > datetime.now():
                return True
    return False

def get_current_user():
    """Get information about the currently logged in user"""
    if is_user_logged_in():
        token = session['session_token']
        return user_sessions[token]['user']
    return None

# Website Pages

@app.route('/')
def home():
    """Main landing page"""
    return render_template('index.html')

@app.route('/login')
def login_page():
    """Login page - redirect to dashboard if already logged in"""
    if is_user_logged_in():
        return redirect(url_for('dashboard'))
    return render_template('login.html')

@app.route('/signup')
def signup_page():
    """Signup page - redirect to dashboard if already logged in"""
    if is_user_logged_in():
        return redirect(url_for('dashboard'))
    return render_template('signup.html')

@app.route('/dashboard')
def dashboard():
    """Dashboard page - only accessible when logged in"""
    if not is_user_logged_in():
        return redirect(url_for('login_page'))
    
    user = get_current_user()
    return render_template('dashboard.html', user=user)

@app.route('/practice')
def practice_page():
    """Practice questions page - only accessible when logged in"""
    if not is_user_logged_in():
        return redirect(url_for('login_page'))
    
    return render_template('practice.html')

@app.route('/practice/<domain>')
def practice_test(domain):
    """Practice test page for specific domain"""
    if not is_user_logged_in():
        return redirect(url_for('login_page'))
    
    # Valid domains
    valid_domains = ['software-engineering', 'data-structures', 'algorithms', 'databases', 'networks', 'operating-systems']
    
    if domain not in valid_domains:
        return redirect(url_for('practice_page'))
    
    return render_template('practice-test.html', domain=domain)

# Practice Questions Data
practice_questions = {
    'software-engineering': [
        {
            'question': 'Which software development model follows a linear sequential approach?',
            'options': ['Agile', 'Waterfall', 'Spiral', 'RAD'],
            'correct': 1
        },
        {
            'question': 'What does SOLID principles stand for in software engineering?',
            'options': ['Single responsibility, Open-closed, Liskov substitution, Interface segregation, Dependency inversion', 'Software Object Logic Implementation Design', 'System Oriented Language Integration Development', 'Structured Object Linking Interface Database'],
            'correct': 0
        },
        {
            'question': 'Which design pattern ensures a class has only one instance?',
            'options': ['Factory', 'Observer', 'Singleton', 'Strategy'],
            'correct': 2
        },
        {
            'question': 'What is the main purpose of version control systems?',
            'options': ['Code compilation', 'Track changes and collaborate', 'Performance optimization', 'Bug detection'],
            'correct': 1
        },
        {
            'question': 'Which testing approach tests individual components?',
            'options': ['Integration testing', 'System testing', 'Unit testing', 'Acceptance testing'],
            'correct': 2
        },
        {
            'question': 'What does CI/CD stand for?',
            'options': ['Code Integration/Code Deployment', 'Continuous Integration/Continuous Deployment', 'Computer Intelligence/Computer Database', 'Central Integration/Central Development'],
            'correct': 1
        },
        {
            'question': 'Which UML diagram shows object interactions over time?',
            'options': ['Class diagram', 'Use case diagram', 'Sequence diagram', 'Activity diagram'],
            'correct': 2
        },
        {
            'question': 'What is refactoring in software development?',
            'options': ['Adding new features', 'Fixing bugs', 'Improving code structure without changing functionality', 'Testing the application'],
            'correct': 2
        },
        {
            'question': 'Which metric measures software complexity?',
            'options': ['Lines of code', 'Cyclomatic complexity', 'Response time', 'Memory usage'],
            'correct': 1
        },
        {
            'question': 'What is the primary goal of software architecture?',
            'options': ['Writing code faster', 'Managing system complexity and structure', 'Reducing development cost', 'Improving user interface'],
            'correct': 1
        }
    ],
    'data-structures': [
        {
            'question': 'Which data structure follows LIFO principle?',
            'options': ['Queue', 'Stack', 'Array', 'Linked List'],
            'correct': 1
        },
        {
            'question': 'What is the time complexity of searching in a balanced binary search tree?',
            'options': ['O(1)', 'O(log n)', 'O(n)', 'O(n²)'],
            'correct': 1
        },
        {
            'question': 'Which data structure is best for implementing recursion?',
            'options': ['Queue', 'Stack', 'Array', 'Hash table'],
            'correct': 1
        },
        {
            'question': 'In a hash table, what happens when two keys hash to the same index?',
            'options': ['Error occurs', 'Collision occurs', 'Data is lost', 'Automatic resize'],
            'correct': 1
        },
        {
            'question': 'Which traversal visits nodes in ascending order in BST?',
            'options': ['Pre-order', 'In-order', 'Post-order', 'Level-order'],
            'correct': 1
        },
        {
            'question': 'What is the space complexity of merge sort?',
            'options': ['O(1)', 'O(log n)', 'O(n)', 'O(n²)'],
            'correct': 2
        },
        {
            'question': 'Which data structure is used for BFS traversal?',
            'options': ['Stack', 'Queue', 'Priority Queue', 'Deque'],
            'correct': 1
        },
        {
            'question': 'What is the worst-case time complexity of quick sort?',
            'options': ['O(n log n)', 'O(n)', 'O(n²)', 'O(log n)'],
            'correct': 2
        },
        {
            'question': 'Which data structure allows insertion and deletion at both ends?',
            'options': ['Stack', 'Queue', 'Deque', 'Array'],
            'correct': 2
        },
        {
            'question': 'In a min-heap, where is the smallest element located?',
            'options': ['At any leaf node', 'At the root', 'At the rightmost node', 'At the last level'],
            'correct': 1
        }
    ],
    'algorithms': [
        {
            'question': 'Which algorithm is used to find shortest path in weighted graphs?',
            'options': ['BFS', 'DFS', 'Dijkstra', 'Kruskal'],
            'correct': 2
        },
        {
            'question': 'What is the time complexity of binary search?',
            'options': ['O(1)', 'O(log n)', 'O(n)', 'O(n log n)'],
            'correct': 1
        },
        {
            'question': 'Which sorting algorithm has the best average-case performance?',
            'options': ['Bubble sort', 'Selection sort', 'Quick sort', 'Insertion sort'],
            'correct': 2
        },
        {
            'question': 'What technique does dynamic programming use?',
            'options': ['Divide and conquer', 'Greedy approach', 'Memoization', 'Backtracking'],
            'correct': 2
        },
        {
            'question': 'Which algorithm finds minimum spanning tree?',
            'options': ['Dijkstra', 'Floyd-Warshall', 'Kruskal', 'Bellman-Ford'],
            'correct': 2
        },
        {
            'question': 'What is the space complexity of recursive factorial?',
            'options': ['O(1)', 'O(log n)', 'O(n)', 'O(n²)'],
            'correct': 2
        },
        {
            'question': 'Which search algorithm works on sorted arrays?',
            'options': ['Linear search', 'Binary search', 'Jump search', 'Both B and C'],
            'correct': 3
        },
        {
            'question': 'What is the best-case time complexity of insertion sort?',
            'options': ['O(1)', 'O(n)', 'O(n log n)', 'O(n²)'],
            'correct': 1
        },
        {
            'question': 'Which algorithm uses divide and conquer strategy?',
            'options': ['Bubble sort', 'Merge sort', 'Selection sort', 'Insertion sort'],
            'correct': 1
        },
        {
            'question': 'What is the time complexity of finding all pairs shortest path using Floyd-Warshall?',
            'options': ['O(n²)', 'O(n³)', 'O(n log n)', 'O(n⁴)'],
            'correct': 1
        }
    ],
    'databases': [
        {
            'question': 'Which normal form eliminates transitive dependencies?',
            'options': ['1NF', '2NF', '3NF', 'BCNF'],
            'correct': 2
        },
        {
            'question': 'What does ACID stand for in database transactions?',
            'options': ['Atomicity, Consistency, Isolation, Durability', 'Automatic, Consistent, Independent, Distributed', 'Atomic, Concurrent, Integrated, Dependent', 'Access, Control, Identity, Database'],
            'correct': 0
        },
        {
            'question': 'Which SQL command is used to remove a table?',
            'options': ['DELETE', 'REMOVE', 'DROP', 'CLEAR'],
            'correct': 2
        },
        {
            'question': 'What is a foreign key?',
            'options': ['A unique identifier', 'A reference to primary key of another table', 'An encrypted key', 'A backup key'],
            'correct': 1
        },
        {
            'question': 'Which join returns all records from both tables?',
            'options': ['INNER JOIN', 'LEFT JOIN', 'RIGHT JOIN', 'FULL OUTER JOIN'],
            'correct': 3
        },
        {
            'question': 'What is database normalization?',
            'options': ['Data encryption', 'Removing redundancy', 'Creating backups', 'Performance optimization'],
            'correct': 1
        },
        {
            'question': 'Which index type allows duplicate values?',
            'options': ['Primary index', 'Unique index', 'Composite index', 'Non-unique index'],
            'correct': 3
        },
        {
            'question': 'What is a deadlock in databases?',
            'options': ['Server crash', 'Two transactions waiting for each other', 'Database corruption', 'Network failure'],
            'correct': 1
        },
        {
            'question': 'Which SQL clause is used to filter groups?',
            'options': ['WHERE', 'HAVING', 'GROUP BY', 'ORDER BY'],
            'correct': 1
        },
        {
            'question': 'What is the purpose of database indexing?',
            'options': ['Data security', 'Faster data retrieval', 'Data backup', 'Storage optimization'],
            'correct': 1
        }
    ],
    'networks': [
        {
            'question': 'Which layer of OSI model handles routing?',
            'options': ['Physical', 'Data Link', 'Network', 'Transport'],
            'correct': 2
        },
        {
            'question': 'What is the maximum length of an Ethernet frame?',
            'options': ['1024 bytes', '1500 bytes', '2048 bytes', '4096 bytes'],
            'correct': 1
        },
        {
            'question': 'Which protocol is connectionless?',
            'options': ['TCP', 'UDP', 'HTTP', 'FTP'],
            'correct': 1
        },
        {
            'question': 'What does DNS stand for?',
            'options': ['Data Network System', 'Domain Name System', 'Digital Network Service', 'Dynamic Name Server'],
            'correct': 1
        },
        {
            'question': 'Which IP address class has the most host addresses?',
            'options': ['Class A', 'Class B', 'Class C', 'Class D'],
            'correct': 0
        },
        {
            'question': 'What is the default port number for HTTP?',
            'options': ['21', '23', '80', '443'],
            'correct': 2
        },
        {
            'question': 'Which protocol is used for secure web browsing?',
            'options': ['HTTP', 'HTTPS', 'FTP', 'SMTP'],
            'correct': 1
        },
        {
            'question': 'What is the purpose of ARP protocol?',
            'options': ['Routing packets', 'Resolving IP to MAC address', 'Error checking', 'Flow control'],
            'correct': 1
        },
        {
            'question': 'Which device operates at the Network layer?',
            'options': ['Hub', 'Switch', 'Router', 'Bridge'],
            'correct': 2
        },
        {
            'question': 'What is the subnet mask for a /24 network?',
            'options': ['255.255.255.0', '255.255.0.0', '255.0.0.0', '255.255.255.255'],
            'correct': 0
        }
    ],
    'operating-systems': [
        {
            'question': 'Which scheduling algorithm can cause starvation?',
            'options': ['Round Robin', 'FCFS', 'SJF', 'Priority'],
            'correct': 3
        },
        {
            'question': 'What is a deadlock?',
            'options': ['System crash', 'Processes waiting for each other indefinitely', 'Memory overflow', 'CPU overload'],
            'correct': 1
        },
        {
            'question': 'Which memory management technique divides memory into fixed-size blocks?',
            'options': ['Segmentation', 'Paging', 'Partitioning', 'Virtual memory'],
            'correct': 1
        },
        {
            'question': 'What is the purpose of system calls?',
            'options': ['Hardware communication', 'Interface between user and kernel', 'Process scheduling', 'Memory allocation'],
            'correct': 1
        },
        {
            'question': 'Which algorithm is used for page replacement?',
            'options': ['FIFO', 'LRU', 'Optimal', 'All of the above'],
            'correct': 3
        },
        {
            'question': 'What is a race condition?',
            'options': ['Fast execution', 'Multiple processes accessing shared data', 'CPU competition', 'Memory race'],
            'correct': 1
        },
        {
            'question': 'Which IPC mechanism is fastest?',
            'options': ['Pipes', 'Message queues', 'Shared memory', 'Sockets'],
            'correct': 2
        },
        {
            'question': 'What is the difference between thread and process?',
            'options': ['No difference', 'Threads share memory space', 'Processes are faster', 'Threads use more memory'],
            'correct': 1
        },
        {
            'question': 'Which file system is used by Windows?',
            'options': ['ext4', 'NTFS', 'FAT32', 'Both B and C'],
            'correct': 3
        },
        {
            'question': 'What is virtual memory?',
            'options': ['RAM only', 'Hard disk only', 'Combination of RAM and disk', 'Cache memory'],
            'correct': 2
        }
    ]
}

# API Endpoints

@app.route('/api/practice/domains', methods=['GET'])
def get_practice_domains():
    """Get available practice domains"""
    if not is_user_logged_in():
        return jsonify({'success': False, 'message': 'Not logged in'}), 401
    
    domains = [
        {
            'id': 'software-engineering',
            'name': 'Software Engineering',
            'description': 'Software development lifecycle, design patterns, testing methodologies',
            'icon': 'fas fa-code',
            'questions': len(practice_questions['software-engineering'])
        },
        {
            'id': 'data-structures',
            'name': 'Data Structures',
            'description': 'Arrays, linked lists, stacks, queues, trees, graphs, and hash tables',
            'icon': 'fas fa-project-diagram',
            'questions': len(practice_questions['data-structures'])
        },
        {
            'id': 'algorithms',
            'name': 'Algorithms',
            'description': 'Sorting, searching, graph algorithms, dynamic programming',
            'icon': 'fas fa-cogs',
            'questions': len(practice_questions['algorithms'])
        },
        {
            'id': 'databases',
            'name': 'Databases',
            'description': 'SQL, normalization, ACID properties, indexing, transactions',
            'icon': 'fas fa-database',
            'questions': len(practice_questions['databases'])
        },
        {
            'id': 'networks',
            'name': 'Computer Networks',
            'description': 'OSI model, TCP/IP, routing, protocols, network security',
            'icon': 'fas fa-network-wired',
            'questions': len(practice_questions['networks'])
        },
        {
            'id': 'operating-systems',
            'name': 'Operating Systems',
            'description': 'Process management, memory management, file systems, scheduling',
            'icon': 'fas fa-desktop',
            'questions': len(practice_questions['operating-systems'])
        }
    ]
    
    return jsonify({'success': True, 'domains': domains})

@app.route('/api/practice/<domain>/questions', methods=['GET'])
def get_practice_questions(domain):
    """Get practice questions for a specific domain"""
    if not is_user_logged_in():
        return jsonify({'success': False, 'message': 'Not logged in'}), 401
    
    if domain not in practice_questions:
        return jsonify({'success': False, 'message': 'Domain not found'}), 404
    
    return jsonify({
        'success': True,
        'domain': domain,
        'questions': practice_questions[domain]
    })

@app.route('/api/practice/submit', methods=['POST'])
def submit_practice_test():
    """Submit practice test answers and get results"""
    if not is_user_logged_in():
        return jsonify({'success': False, 'message': 'Not logged in'}), 401
    
    try:
        data = request.get_json()
        domain = data.get('domain')
        answers = data.get('answers', [])
        
        if domain not in practice_questions:
            return jsonify({'success': False, 'message': 'Invalid domain'}), 400
        
        questions = practice_questions[domain]
        correct_count = 0
        total_questions = len(questions)
        
        for i, answer in enumerate(answers):
            if i < total_questions and answer == questions[i]['correct']:
                correct_count += 1
        
        score_percentage = round((correct_count / total_questions) * 100)
        
        return jsonify({
            'success': True,
            'result': {
                'domain': domain,
                'correct': correct_count,
                'total': total_questions,
                'percentage': score_percentage,
                'passed': score_percentage >= 70
            }
        })
        
    except Exception as e:
        return jsonify({'success': False, 'message': 'Failed to submit test'}), 500

@app.route('/api/signup', methods=['POST'])
def signup():
    """Handle user registration"""
    try:
        # Get data from form
        data = request.get_json()
        
        # Check if all required fields are provided
        required_fields = ['firstName', 'lastName', 'email', 'password']
        for field in required_fields:
            if not data.get(field):
                return jsonify({
                    'success': False,
                    'message': f'{field} is required'
                }), 400
        
        # Get user data
        first_name = data['firstName'].strip()
        last_name = data['lastName'].strip()
        email = data['email'].strip().lower()
        password = data['password']
        
        # Validate email format
        if not is_valid_email(email):
            return jsonify({
                'success': False,
                'message': 'Please enter a valid email address'
            }), 400
        
        # Check if user already exists
        if email in users:
            return jsonify({
                'success': False,
                'message': 'An account with this email already exists'
            }), 400
        
        # Check password length
        if len(password) < 8:
            return jsonify({
                'success': False,
                'message': 'Password must be at least 8 characters long'
            }), 400
        
        # Create new user
        users[email] = {
            'firstName': first_name,
            'lastName': last_name,
            'email': email,
            'password': hash_password(password),
            'created_at': datetime.now().isoformat()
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
def login():
    """Handle user login"""
    try:
        # Get data from form
        data = request.get_json()
        
        email = data.get('email', '').strip().lower()
        password = data.get('password', '')
        remember_me = data.get('remember', False)
        
        # Check if email and password are provided
        if not email or not password:
            return jsonify({
                'success': False,
                'message': 'Email and password are required'
            }), 400
        
        # Check if user exists and password is correct
        if email not in users or users[email]['password'] != hash_password(password):
            return jsonify({
                'success': False,
                'message': 'Invalid email or password'
            }), 401
        
        # Create user session
        session_token = create_session_token()
        
        # Set session expiry (30 days if remember me, otherwise 24 hours)
        if remember_me:
            expires = datetime.now() + timedelta(days=30)
        else:
            expires = datetime.now() + timedelta(hours=24)
        
        # Save session
        user_sessions[session_token] = {
            'user': users[email],
            'expires': expires,
            'created_at': datetime.now()
        }
        
        # Set session cookie
        session['session_token'] = session_token
        session.permanent = remember_me
        
        return jsonify({
            'success': True,
            'message': 'Login successful!',
            'user': {
                'firstName': users[email]['firstName'],
                'lastName': users[email]['lastName'],
                'email': users[email]['email']
            }
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': 'Login failed. Please try again.'
        }), 500

@app.route('/api/logout', methods=['POST'])
def logout():
    """Handle user logout"""
    try:
        if 'session_token' in session:
            token = session['session_token']
            # Remove session from memory
            if token in user_sessions:
                del user_sessions[token]
            # Clear browser session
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
def get_user():
    """Get current user information"""
    if not is_user_logged_in():
        return jsonify({
            'success': False,
            'message': 'Not logged in'
        }), 401
    
    user = get_current_user()
    return jsonify({
        'success': True,
        'user': {
            'firstName': user['firstName'],
            'lastName': user['lastName'],
            'email': user['email']
        }
    }), 200

# File serving routes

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
    """Serve image and other asset files"""
    return send_from_directory('assets', filename)

# Error handlers

@app.errorhandler(404)
def page_not_found(error):
    """Handle 404 errors by showing home page"""
    return render_template('index.html'), 404

@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors"""
    return jsonify({
        'success': False,
        'message': 'Internal server error'
    }), 500

# Configuration
app.template_folder = '.'
app.static_folder = '.'

# Run the application
if __name__ == '__main__':
    # Create a demo user for testing
    users['demo@example.com'] = {
        'firstName': 'Demo',
        'lastName': 'User',
        'email': 'demo@example.com',
        'password': hash_password('password123'),
        'created_at': datetime.now().isoformat()
    }
    
    print("🚀 Interview Assistant App Starting...")
    print("📧 Demo user: demo@example.com")
    print("🔐 Demo password: password123")
    print("🌐 Server running on http://0.0.0.0:5000")
    
    app.run(host='0.0.0.0', port=5000, debug=True)
