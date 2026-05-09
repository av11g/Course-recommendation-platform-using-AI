"""
Main Flask application for Learning Recommendation System
"""

import os
from flask import Flask, render_template, session
from config import config
from models import db
from flask_sqlalchemy import SQLAlchemy
from datetime import timedelta

# Import blueprints
from routes import auth_bp
from routes.main import main_bp
from api import api_bp


def create_app(config_name=None):
    """Application factory"""
    
    # Get config name
    if config_name is None:
        config_name = os.environ.get('FLASK_ENV', 'development')
    
    # Create Flask app
    app = Flask(__name__, 
                template_folder='templates',
                static_folder='static')
    
    # Load configuration
    app.config.from_object(config[config_name])
    
    # Initialize database
    db.init_app(app)
    
    # Set session configuration
    app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(days=7)
    app.config['SESSION_REFRESH_EACH_REQUEST'] = True
    
    # Register blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(main_bp)
    app.register_blueprint(api_bp)
    
    # Create database tables
    with app.app_context():
        db.create_all()
    
    # Error handlers
    @app.errorhandler(404)
    def not_found(error):
        return render_template('errors/404.html'), 404
    
    @app.errorhandler(500)
    def server_error(error):
        return render_template('errors/500.html'), 500
    
    @app.errorhandler(403)
    def forbidden(error):
        return render_template('errors/403.html'), 403
    
    # Before request
    @app.before_request
    def before_request():
        session.permanent = True
        app.permanent_session_lifetime = timedelta(days=7)
    
    # Context processor for templates
    @app.context_processor
    def inject_user():
        user = None
        if 'user_id' in session:
            from services import AuthService
            user = AuthService.get_user_by_id(session['user_id'])
        return {'current_user': user}
    
    return app


if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, host='0.0.0.0', port=5000)
