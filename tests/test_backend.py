"""
Comprehensive test suite for SmartExpense Backend
Tests authentication, expenses, and analytics functionality
"""

import sys
import os
import pytest
import json
import tempfile
from datetime import datetime, timedelta
import uuid

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))

from app import app, get_db, init_db, seed_categories


@pytest.fixture
def client():
    """Create test client with in-memory database"""
    app.config['DATABASE_PATH'] = ':memory:'
    app.config['TESTING'] = True

    with app.app_context():
        init_db()
        seed_categories()

    with app.test_client() as client:
        yield client


@pytest.fixture
def test_user(client):
    """Create a test user with unique email"""
    unique_email = f'test_{uuid.uuid4().hex[:8]}@example.com'
    response = client.post(
        '/api/auth/register',
        json={'email': unique_email, 'password': 'password123'},
        content_type='application/json',
    )
    assert response.status_code == 201
    return {'user_id': response.get_json()['user_id'], 'email': unique_email, 'password': 'password123'}


@pytest.fixture
def test_expense(client, test_user):
    """Create a test expense"""
    response = client.post(
        '/api/expenses',
        json={
            'user_id': test_user['user_id'],
            'name': 'Netflix',
            'amount': 15.99,
            'category': 'Streaming',
            'frequency': 'monthly',
            'start_date': '2024-01-01',
            'description': 'Netflix subscription',
        },
        content_type='application/json',
    )
    assert response.status_code == 201
    return response.get_json()['expense_id']


# ==================== Authentication Tests ====================


class TestAuthentication:
    def test_register_success(self, client):
        """Test successful user registration"""
        unique_email = f'newuser_{uuid.uuid4().hex[:8]}@example.com'
        response = client.post(
            '/api/auth/register',
            json={'email': unique_email, 'password': 'password123'},
            content_type='application/json',
        )
        assert response.status_code == 201
        data = response.get_json()
        assert 'user_id' in data
        assert data['message'] == 'User registered successfully'

    def test_register_duplicate_email(self, client):
        """Test registration with duplicate email"""
        # Register first user
        unique_email = f'duplicate_{uuid.uuid4().hex[:8]}@example.com'
        response1 = client.post(
            '/api/auth/register',
            json={'email': unique_email, 'password': 'password123'},
            content_type='application/json',
        )
        assert response1.status_code == 201

        # Try to register with same email
        response2 = client.post(
            '/api/auth/register',
            json={'email': unique_email, 'password': 'password123'},
            content_type='application/json',
        )
        assert response2.status_code == 409
        assert 'already registered' in response2.get_json()['error']

    def test_register_invalid_email(self, client):
        """Test registration with invalid email"""
        response = client.post(
            '/api/auth/register',
            json={'email': 'invalid-email', 'password': 'password123'},
            content_type='application/json',
        )
        assert response.status_code == 400
        assert 'invalid email' in response.get_json()['error'].lower()

    def test_register_short_password(self, client):
        """Test registration with password < 6 characters"""
        unique_email = f'short_pass_{uuid.uuid4().hex[:8]}@example.com'
        response = client.post(
            '/api/auth/register',
            json={'email': unique_email, 'password': '12345'},
            content_type='application/json',
        )
        assert response.status_code == 400
        assert 'at least 6 characters' in response.get_json()['error']

    def test_register_missing_fields(self, client):
        """Test registration with missing fields"""
        response = client.post(
            '/api/auth/register',
            json={'email': f'missing_{uuid.uuid4().hex[:8]}@example.com'},
            content_type='application/json',
        )
        assert response.status_code == 400

    def test_login_success(self, client, test_user):
        """Test successful login"""
        response = client.post(
            '/api/auth/login',
            json={'email': test_user['email'], 'password': 'password123'},
            content_type='application/json',
        )
        assert response.status_code == 200
        data = response.get_json()
        assert data['user_id'] == test_user['user_id']
        assert 'Login successful' in data['message']

    def test_login_invalid_password(self, client, test_user):
        """Test login with invalid password"""
        response = client.post(
            '/api/auth/login',
            json={'email': test_user['email'], 'password': 'wrongpassword'},
            content_type='application/json',
        )
        assert response.status_code == 401
        assert 'Invalid' in response.get_json()['error']

    def test_login_nonexistent_user(self, client):
        """Test login with non-existent user"""
        response = client.post(
            '/api/auth/login',
            json={'email': 'nonexistent@example.com', 'password': 'password123'},
            content_type='application/json',
        )
        assert response.status_code == 401


# ==================== Expense Tests ====================


class TestExpenses:
    def test_create_expense(self, client, test_user):
        """Test creating an expense"""
        response = client.post(
            '/api/expenses',
            json={
                'user_id': test_user['user_id'],
                'name': 'Spotify',
                'amount': 9.99,
                'category': 'Music',
                'frequency': 'monthly',
                'start_date': '2024-01-01',
                'description': 'Premium music',
            },
            content_type='application/json',
        )
        assert response.status_code == 201
        data = response.get_json()
        assert 'expense_id' in data

    def test_create_expense_invalid_frequency(self, client, test_user):
        """Test creating expense with invalid frequency"""
        response = client.post(
            '/api/expenses',
            json={
                'user_id': test_user['user_id'],
                'name': 'Test',
                'amount': 10,
                'category': 'Streaming',
                'frequency': 'invalid_freq',
                'start_date': '2024-01-01',
            },
            content_type='application/json',
        )
        assert response.status_code == 400
        assert 'Invalid frequency' in response.get_json()['error']

    def test_create_expense_negative_amount(self, client, test_user):
        """Test creating expense with negative amount"""
        response = client.post(
            '/api/expenses',
            json={
                'user_id': test_user['user_id'],
                'name': 'Test',
                'amount': -10,
                'category': 'Streaming',
                'frequency': 'monthly',
                'start_date': '2024-01-01',
            },
            content_type='application/json',
        )
        assert response.status_code == 400
        assert 'greater than 0' in response.get_json()['error']

    def test_create_expense_invalid_date(self, client, test_user):
        """Test creating expense with invalid date format"""
        response = client.post(
            '/api/expenses',
            json={
                'user_id': test_user['user_id'],
                'name': 'Test',
                'amount': 10,
                'category': 'Streaming',
                'frequency': 'monthly',
                'start_date': 'invalid-date',
            },
            content_type='application/json',
        )
        assert response.status_code == 400
        assert 'Invalid date format' in response.get_json()['error']

    def test_create_expense_missing_fields(self, client, test_user):
        """Test creating expense with missing required fields"""
        response = client.post(
            '/api/expenses',
            json={'user_id': test_user['user_id'], 'name': 'Test'},
            content_type='application/json',
        )
        assert response.status_code == 400
        assert 'Missing required fields' in response.get_json()['error']

    def test_get_expenses(self, client, test_user, test_expense):
        """Test retrieving user expenses"""
        response = client.get(f'/api/expenses?user_id={test_user["user_id"]}')
        assert response.status_code == 200
        data = response.get_json()
        assert isinstance(data, list)
        assert len(data) > 0
        assert data[0]['id'] == test_expense

    def test_get_expenses_empty(self, client, test_user):
        """Test getting expenses for user with no expenses"""
        response = client.get(f'/api/expenses?user_id={test_user["user_id"]}')
        assert response.status_code == 200
        assert response.get_json() == []

    def test_update_expense(self, client, test_user, test_expense):
        """Test updating an expense"""
        response = client.put(
            f'/api/expenses/{test_expense}',
            json={'amount': 19.99, 'description': 'Updated description'},
            content_type='application/json',
        )
        assert response.status_code == 200

        # Verify update
        expenses = client.get(f'/api/expenses?user_id={test_user["user_id"]}').get_json()
        assert expenses[0]['amount'] == 19.99
        assert expenses[0]['description'] == 'Updated description'

    def test_update_expense_not_found(self, client):
        """Test updating non-existent expense"""
        response = client.put(
            '/api/expenses/99999',
            json={'amount': 10},
            content_type='application/json',
        )
        assert response.status_code == 404

    def test_delete_expense(self, client, test_user, test_expense):
        """Test deleting an expense"""
        response = client.delete(f'/api/expenses/{test_expense}')
        assert response.status_code == 200

        # Verify deletion (soft delete)
        expenses = client.get(f'/api/expenses?user_id={test_user["user_id"]}').get_json()
        assert len(expenses) == 0

    def test_delete_expense_not_found(self, client):
        """Test deleting non-existent expense"""
        response = client.delete('/api/expenses/99999')
        assert response.status_code == 200  # Soft delete doesn't error


# ==================== Analytics Tests ====================


class TestAnalytics:
    def test_get_summary_empty(self, client, test_user):
        """Test analytics summary with no expenses"""
        response = client.get(f'/api/analytics/summary?user_id={test_user["user_id"]}')
        assert response.status_code == 200
        data = response.get_json()
        assert data['monthly_total'] == 0
        assert data['yearly_total'] == 0
        assert data['by_category'] == []

    def test_get_summary_with_expenses(self, client, test_user, test_expense):
        """Test analytics summary with expenses"""
        # Add multiple expenses
        client.post(
            '/api/expenses',
            json={
                'user_id': test_user['user_id'],
                'name': 'Spotify',
                'amount': 9.99,
                'category': 'Music',
                'frequency': 'monthly',
                'start_date': '2024-01-01',
            },
            content_type='application/json',
        )

        response = client.get(f'/api/analytics/summary?user_id={test_user["user_id"]}')
        assert response.status_code == 200
        data = response.get_json()

        # 15.99 + 9.99 = 25.98 per month
        assert 25 < data['monthly_total'] < 26
        assert data['by_category']  # Should have categories
        assert data['by_frequency']['monthly'] == 2

    def test_monthly_to_yearly_conversion(self, client, test_user):
        """Test monthly to yearly conversion calculation"""
        client.post(
            '/api/expenses',
            json={
                'user_id': test_user['user_id'],
                'name': 'Annual subscription',
                'amount': 120,
                'category': 'Software',
                'frequency': 'yearly',
                'start_date': '2024-01-01',
            },
            content_type='application/json',
        )

        response = client.get(f'/api/analytics/summary?user_id={test_user["user_id"]}')
        data = response.get_json()

        # 120/12 = 10 per month
        assert 9.9 < data['monthly_total'] < 10.1
        # Should be 120 for yearly
        assert 119 < data['yearly_total'] < 121

    def test_find_duplicates_empty(self, client, test_user):
        """Test duplicate detection with no expenses"""
        response = client.get(f'/api/analytics/duplicates?user_id={test_user["user_id"]}')
        assert response.status_code == 200
        data = response.get_json()
        assert data['potential_duplicates'] == []

    def test_find_duplicates_with_duplicates(self, client, test_user):
        """Test duplicate detection with multiple services in same category"""
        # Add two streaming services
        client.post(
            '/api/expenses',
            json={
                'user_id': test_user['user_id'],
                'name': 'Netflix',
                'amount': 15.99,
                'category': 'Streaming',
                'frequency': 'monthly',
                'start_date': '2024-01-01',
            },
            content_type='application/json',
        )

        client.post(
            '/api/expenses',
            json={
                'user_id': test_user['user_id'],
                'name': 'Disney+',
                'amount': 12.99,
                'category': 'Streaming',
                'frequency': 'monthly',
                'start_date': '2024-01-01',
            },
            content_type='application/json',
        )

        response = client.get(f'/api/analytics/duplicates?user_id={test_user["user_id"]}')
        assert response.status_code == 200
        data = response.get_json()
        assert len(data['potential_duplicates']) > 0


# ==================== Categories Tests ====================


class TestCategories:
    def test_get_categories(self, client):
        """Test retrieving categories"""
        response = client.get('/api/categories')
        assert response.status_code == 200
        categories = response.get_json()
        assert isinstance(categories, list)
        assert len(categories) > 0
        assert any(cat['name'] == 'Streaming' for cat in categories)


# ==================== Health Check Tests ====================


class TestHealthCheck:
    def test_health_check(self, client):
        """Test API health check endpoint"""
        response = client.get('/api/health')
        assert response.status_code == 200
        data = response.get_json()
        assert data['status'] == 'healthy'
        assert 'timestamp' in data


# ==================== Error Handling Tests ====================


class TestErrorHandling:
    def test_404_not_found(self, client):
        """Test 404 error handling"""
        response = client.get('/api/nonexistent')
        assert response.status_code == 404

    def test_missing_user_id_parameter(self, client):
        """Test missing user_id parameter"""
        response = client.get('/api/expenses')
        assert response.status_code == 400

    def test_invalid_json(self, client):
        """Test invalid JSON in request body"""
        response = client.post(
            '/api/auth/login',
            data='invalid json',
            content_type='application/json',
        )
        assert response.status_code != 201


# ==================== Integration Tests ====================


class TestIntegration:
    def test_full_user_workflow(self, client):
        """Test complete user workflow: register, login, add expenses, view analytics"""
        unique_email = f'workflow_{uuid.uuid4().hex[:8]}@example.com'

        # Register
        reg_response = client.post(
            '/api/auth/register',
            json={'email': unique_email, 'password': 'password123'},
            content_type='application/json',
        )
        assert reg_response.status_code == 201
        user_id = reg_response.get_json()['user_id']

        # Login
        login_response = client.post(
            '/api/auth/login',
            json={'email': unique_email, 'password': 'password123'},
            content_type='application/json',
        )
        assert login_response.status_code == 200

        # Add expenses
        for i in range(3):
            response = client.post(
                '/api/expenses',
                json={
                    'user_id': user_id,
                    'name': f'Service {i}',
                    'amount': 10 + i,
                    'category': 'Streaming',
                    'frequency': 'monthly',
                    'start_date': '2024-01-01',
                },
                content_type='application/json',
            )
            assert response.status_code == 201

        # Get expenses
        expenses_response = client.get(f'/api/expenses?user_id={user_id}')
        assert expenses_response.status_code == 200
        expenses = expenses_response.get_json()
        assert len(expenses) == 3

        # Get analytics
        analytics_response = client.get(f'/api/analytics/summary?user_id={user_id}')
        assert analytics_response.status_code == 200
        analytics = analytics_response.get_json()
        assert analytics['monthly_total'] > 0

        # Find duplicates
        duplicates_response = client.get(f'/api/analytics/duplicates?user_id={user_id}')
        assert duplicates_response.status_code == 200


if __name__ == '__main__':
    pytest.main([__file__, '-v', '--tb=short'])
