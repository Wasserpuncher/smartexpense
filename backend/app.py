"""
SmartExpense Backend - Main Flask Application
A subscription and expense tracker with AI insights
"""
import os
import sqlite3
import math
import json
from datetime import datetime, timedelta
from flask import Flask, request, jsonify
from flask_cors import CORS
from werkzeug.security import generate_password_hash, check_password_hash
import logging

app = Flask(__name__)
CORS(app)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-key-change-in-production')

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Database configuration
DB_PATH = os.path.join(os.path.dirname(__file__), 'smartexpense.db')

def get_db():
    """Get database connection"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initialize database with schema"""
    conn = get_db()
    cursor = conn.cursor()

    # Users table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # Expenses table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            name TEXT NOT NULL,
            amount REAL NOT NULL,
            category TEXT NOT NULL,
            frequency TEXT NOT NULL,
            start_date DATE NOT NULL,
            end_date DATE,
            description TEXT,
            active BOOLEAN DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    ''')

    # Categories reference
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS categories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL,
            icon TEXT
        )
    ''')

    conn.commit()
    conn.close()

def seed_categories():
    """Seed default categories"""
    conn = get_db()
    cursor = conn.cursor()

    categories = [
        ('Streaming', '📺'),
        ('Music', '🎵'),
        ('Software', '💻'),
        ('Fitness', '💪'),
        ('Food & Dining', '🍽️'),
        ('Transportation', '🚗'),
        ('Shopping', '🛍️'),
        ('Education', '📚'),
        ('Insurance', '🛡️'),
        ('Utilities', '⚡'),
        ('Other', '📌')
    ]

    for name, icon in categories:
        try:
            cursor.execute('INSERT INTO categories (name, icon) VALUES (?, ?)', (name, icon))
        except sqlite3.IntegrityError:
            pass

    conn.commit()
    conn.close()

# Initialize database on startup
if not os.path.exists(DB_PATH):
    init_db()
    seed_categories()
    logger.info("Database initialized successfully")

# ==================== Authentication Routes ====================

@app.route('/api/auth/register', methods=['POST'])
def register():
    """Register a new user"""
    try:
        data = request.get_json()

        if not data or not data.get('email') or not data.get('password'):
            return jsonify({'error': 'Email and password required'}), 400

        email = data['email'].strip().lower()
        password = data['password']

        # Validate email format
        if '@' not in email or '.' not in email:
            return jsonify({'error': 'Invalid email format'}), 400

        if len(password) < 6:
            return jsonify({'error': 'Password must be at least 6 characters'}), 400

        conn = get_db()
        cursor = conn.cursor()

        password_hash = generate_password_hash(password)

        try:
            cursor.execute(
                'INSERT INTO users (email, password_hash) VALUES (?, ?)',
                (email, password_hash)
            )
            conn.commit()
            user_id = cursor.lastrowid
            conn.close()

            return jsonify({
                'message': 'User registered successfully',
                'user_id': user_id
            }), 201
        except sqlite3.IntegrityError:
            conn.close()
            return jsonify({'error': 'Email already registered'}), 409

    except Exception as e:
        logger.error(f"Registration error: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/api/auth/login', methods=['POST'])
def login():
    """Login user"""
    try:
        data = request.get_json()

        if not data or not data.get('email') or not data.get('password'):
            return jsonify({'error': 'Email and password required'}), 400

        email = data['email'].strip().lower()
        password = data['password']

        conn = get_db()
        cursor = conn.cursor()
        cursor.execute('SELECT id, password_hash FROM users WHERE email = ?', (email,))
        user = cursor.fetchone()
        conn.close()

        if not user or not check_password_hash(user['password_hash'], password):
            return jsonify({'error': 'Invalid email or password'}), 401

        return jsonify({
            'message': 'Login successful',
            'user_id': user['id']
        }), 200

    except Exception as e:
        logger.error(f"Login error: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500

# ==================== Expense Routes ====================

@app.route('/api/expenses', methods=['GET'])
def get_expenses():
    """Get all expenses for a user"""
    try:
        user_id = request.args.get('user_id', type=int)

        if not user_id:
            return jsonify({'error': 'user_id required'}), 400

        conn = get_db()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT * FROM expenses
            WHERE user_id = ? AND active = 1
            ORDER BY created_at DESC
        ''', (user_id,))

        expenses = [dict(row) for row in cursor.fetchall()]
        conn.close()

        return jsonify(expenses), 200

    except Exception as e:
        logger.error(f"Get expenses error: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500

def expense_validation_error(data):
    if not isinstance(data, dict):
        return 'Expected a JSON object'
    if 'amount' in data:
        amount = data['amount']
        if type(amount) not in (int, float):
            return 'Amount must be greater than 0'
        try:
            if not math.isfinite(amount) or round(float(amount), 2) <= 0:
                return 'Amount must be greater than 0'
        except OverflowError:
            return 'Amount must be greater than 0'
    if 'frequency' in data and data['frequency'] not in ['daily', 'weekly', 'monthly', 'yearly', 'once']:
        return 'Invalid frequency'
    return None

@app.route('/api/expenses', methods=['POST'])
def create_expense():
    """Create a new expense"""
    try:
        data = request.get_json()

        required_fields = ['user_id', 'name', 'amount', 'category', 'frequency', 'start_date']
        if not isinstance(data, dict) or not all(field in data for field in required_fields):
            return jsonify({'error': 'Missing required fields'}), 400

        error = expense_validation_error(data)
        if error:
            return jsonify({'error': error}), 400

        try:
            datetime.strptime(data['start_date'], '%Y-%m-%d')
        except ValueError:
            return jsonify({'error': 'Invalid date format (use YYYY-MM-DD)'}), 400

        conn = get_db()
        cursor = conn.cursor()

        cursor.execute('''
            INSERT INTO expenses
            (user_id, name, amount, category, frequency, start_date, description)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (
            data['user_id'],
            data['name'][:100],
            round(float(data['amount']), 2),
            data['category'],
            data['frequency'],
            data['start_date'],
            data.get('description', '')[:500]
        ))

        conn.commit()
        expense_id = cursor.lastrowid
        conn.close()

        return jsonify({
            'message': 'Expense created successfully',
            'expense_id': expense_id
        }), 201

    except Exception as e:
        logger.error(f"Create expense error: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/api/expenses/<int:expense_id>', methods=['PUT'])
def update_expense(expense_id):
    """Update an expense"""
    try:
        data = request.get_json()

        conn = get_db()
        cursor = conn.cursor()

        # Verify expense exists
        cursor.execute('SELECT * FROM expenses WHERE id = ?', (expense_id,))
        if not cursor.fetchone():
            conn.close()
            return jsonify({'error': 'Expense not found'}), 404

        error = expense_validation_error(data)
        if error:
            conn.close()
            return jsonify({'error': error}), 400

        # Build dynamic update query
        updates = []
        values = []

        allowed_fields = ['name', 'amount', 'category', 'frequency', 'description']
        for field in allowed_fields:
            if field in data:
                updates.append(f"{field} = ?")
                values.append(round(float(data[field]), 2) if field == 'amount' else data[field])

        if not updates:
            conn.close()
            return jsonify({'error': 'No fields to update'}), 400

        values.append(expense_id)

        cursor.execute(f'''
            UPDATE expenses
            SET {', '.join(updates)}, updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
        ''', values)

        conn.commit()
        conn.close()

        return jsonify({'message': 'Expense updated successfully'}), 200

    except Exception as e:
        logger.error(f"Update expense error: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/api/expenses/<int:expense_id>', methods=['DELETE'])
def delete_expense(expense_id):
    """Delete an expense (soft delete)"""
    try:
        conn = get_db()
        cursor = conn.cursor()

        cursor.execute('UPDATE expenses SET active = 0 WHERE id = ?', (expense_id,))
        conn.commit()
        conn.close()

        return jsonify({'message': 'Expense deleted successfully'}), 200

    except Exception as e:
        logger.error(f"Delete expense error: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500

# ==================== Analytics Routes ====================

@app.route('/api/analytics/summary', methods=['GET'])
def get_summary():
    """Get expense summary analytics"""
    try:
        user_id = request.args.get('user_id', type=int)

        if not user_id:
            return jsonify({'error': 'user_id required'}), 400

        conn = get_db()
        cursor = conn.cursor()

        # Total monthly cost
        cursor.execute('''
            SELECT
                SUM(CASE WHEN frequency = 'daily' THEN amount * 30
                         WHEN frequency = 'weekly' THEN amount * 4.33
                         WHEN frequency = 'monthly' THEN amount
                         WHEN frequency = 'yearly' THEN amount / 12
                         WHEN frequency = 'once' THEN 0
                         ELSE 0 END) as monthly_total
            FROM expenses
            WHERE user_id = ? AND active = 1
        ''', (user_id,))

        monthly_result = cursor.fetchone()
        monthly_total = monthly_result['monthly_total'] or 0

        # By category
        cursor.execute('''
            SELECT
                category,
                COUNT(*) as count,
                SUM(CASE WHEN frequency = 'daily' THEN amount * 30
                         WHEN frequency = 'weekly' THEN amount * 4.33
                         WHEN frequency = 'monthly' THEN amount
                         WHEN frequency = 'yearly' THEN amount / 12
                         ELSE 0 END) as monthly_cost
            FROM expenses
            WHERE user_id = ? AND active = 1
            GROUP BY category
            ORDER BY monthly_cost DESC
        ''', (user_id,))

        by_category = [dict(row) for row in cursor.fetchall()]

        # Count by frequency
        cursor.execute('''
            SELECT
                frequency,
                COUNT(*) as count
            FROM expenses
            WHERE user_id = ? AND active = 1
            GROUP BY frequency
        ''', (user_id,))

        by_frequency = {row['frequency']: row['count'] for row in cursor.fetchall()}

        conn.close()

        return jsonify({
            'monthly_total': round(monthly_total, 2),
            'yearly_total': round(monthly_total * 12, 2),
            'by_category': by_category,
            'by_frequency': by_frequency
        }), 200

    except Exception as e:
        logger.error(f"Analytics error: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/api/analytics/duplicates', methods=['GET'])
def find_duplicates():
    """Find potential duplicate subscriptions"""
    try:
        user_id = request.args.get('user_id', type=int)

        if not user_id:
            return jsonify({'error': 'user_id required'}), 400

        conn = get_db()
        cursor = conn.cursor()

        # Find expenses in same category with similar names
        cursor.execute('''
            SELECT
                category,
                GROUP_CONCAT(id) as ids,
                GROUP_CONCAT(name) as names,
                COUNT(*) as count
            FROM expenses
            WHERE user_id = ? AND active = 1
            GROUP BY category
            HAVING count > 1
        ''', (user_id,))

        potential_duplicates = [dict(row) for row in cursor.fetchall()]

        conn.close()

        return jsonify({
            'potential_duplicates': potential_duplicates,
            'recommendations': "Review items in same category - you might be paying for duplicate services"
        }), 200

    except Exception as e:
        logger.error(f"Duplicates error: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/api/categories', methods=['GET'])
def get_categories():
    """Get all categories"""
    try:
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM categories ORDER BY name')

        categories = [dict(row) for row in cursor.fetchall()]
        conn.close()

        return jsonify(categories), 200

    except Exception as e:
        logger.error(f"Get categories error: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500

# ==================== Health Check ====================

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({'status': 'healthy', 'timestamp': datetime.now().isoformat()}), 200

# ==================== Error Handlers ====================

@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    logger.error(f"Internal server error: {str(error)}")
    return jsonify({'error': 'Internal server error'}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
