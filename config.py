"""
Configuration file for the Learning Recommendation System
"""

import os
from datetime import timedelta

class Config:
    """Base configuration"""
    # Flask
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    DEBUG = False
    TESTING = False
    
    # Database
    MYSQL_HOST = os.environ.get('MYSQL_HOST') or 'localhost'
    MYSQL_USER = os.environ.get('MYSQL_USER') or 'root'
    MYSQL_PASSWORD = os.environ.get('MYSQL_PASSWORD') or 'av@110406'
    MYSQL_DB = os.environ.get('MYSQL_DB') or 'learning_platform'
    
    # Database connection string
    SQLALCHEMY_DATABASE_URI = 'mysql+pymysql://root:av%40110406@localhost/learning_platform'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Session
    PERMANENT_SESSION_LIFETIME = timedelta(days=7)
    SESSION_COOKIE_SECURE = True
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
    
    # API Keys
    YOUTUBE_API_KEY = os.environ.get('YOUTUBE_API_KEY') or 'your-youtube-api-key'
    COURSERA_API_KEY = os.environ.get('COURSERA_API_KEY') or 'your-coursera-api-key'
    
    # Pagination
    ITEMS_PER_PAGE = 12
    
    # Recommendation settings
    RECOMMENDATION_COUNT = 10
    SIMILAR_USERS_COUNT = 5


class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True
    SESSION_COOKIE_SECURE = False


class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    SESSION_COOKIE_SECURE = True


class TestingConfig(Config):
    """Testing configuration"""
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    SESSION_COOKIE_SECURE = False


config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}
