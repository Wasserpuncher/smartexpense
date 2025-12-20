"""
Configuration for SmartExpense Backend
"""
import os
from datetime import timedelta

class Config:
    """Base configuration"""
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key'
    DATABASE_PATH = os.environ.get('DATABASE_PATH') or 'smartexpense.db'
    DEBUG = False
    TESTING = False
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max file size

class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True
    FLASK_ENV = 'development'

class TestingConfig(Config):
    """Testing configuration"""
    TESTING = True
    DATABASE_PATH = ':memory:'
    FLASK_ENV = 'testing'

class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    FLASK_ENV = 'production'

# Frequency multipliers for monthly calculation
FREQUENCY_MULTIPLIERS = {
    'daily': 30,
    'weekly': 4.33,
    'monthly': 1,
    'yearly': 1/12,
    'once': 0
}

# Valid categories
VALID_CATEGORIES = [
    'Streaming',
    'Music',
    'Software',
    'Fitness',
    'Food & Dining',
    'Transportation',
    'Shopping',
    'Education',
    'Insurance',
    'Utilities',
    'Other'
]

# Valid frequencies
VALID_FREQUENCIES = ['daily', 'weekly', 'monthly', 'yearly', 'once']
