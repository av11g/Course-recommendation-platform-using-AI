"""
Authentication routes for user registration and login
"""

from flask import Blueprint, render_template, request, jsonify, session, redirect, url_for
from services import AuthService
from models import db, User
from functools import wraps

auth_bp = Blueprint('auth', __name__, url_prefix='/auth')


def login_required(f):
    """Decorator to check if user is logged in"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_function


@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    """User registration page and handler"""
    if request.method == 'GET':
        return render_template('auth/register.html')
    
    # POST request - handle registration
    data = request.get_json() if request.is_json else request.form
    
    username = data.get('username', '').strip()
    email = data.get('email', '').strip()
    password = data.get('password', '')
    first_name = data.get('first_name', '').strip()
    last_name = data.get('last_name', '').strip()
    
    # Register user
    success, message, user = AuthService.register_user(
        username, email, password, first_name, last_name
    )
    
    if success:
        session['user_id'] = user.id
        session['username'] = user.username
        session.permanent = True
        
        if request.is_json:
            return jsonify({'success': True, 'message': message, 'redirect': '/preferences'})
        return redirect(url_for('main.preferences'))
    else:
        if request.is_json:
            return jsonify({'success': False, 'message': message}), 400
        return render_template('auth/register.html', error=message), 400


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """User login page and handler"""
    if request.method == 'GET':
        if 'user_id' in session:
            return redirect(url_for('main.dashboard'))
        return render_template('auth/login.html')
    
    # POST request - handle login
    data = request.get_json() if request.is_json else request.form
    
    username = data.get('username', '').strip()
    password = data.get('password', '')
    
    success, message, user = AuthService.login_user(username, password)
    
    if success:
        session['user_id'] = user.id
        session['username'] = user.username
        session.permanent = True
        
        if request.is_json:
            return jsonify({'success': True, 'message': message, 'redirect': '/dashboard'})
        return redirect(url_for('main.dashboard'))
    else:
        if request.is_json:
            return jsonify({'success': False, 'message': message}), 401
        return render_template('auth/login.html', error=message), 401


@auth_bp.route('/logout')
def logout():
    """Logout user"""
    session.clear()
    return redirect(url_for('auth.login'))


@auth_bp.route('/check-username', methods=['POST'])
def check_username():
    """Check if username is available"""
    data = request.get_json()
    username = data.get('username', '').strip()
    
    valid, message = AuthService.validate_username(username)
    
    if not valid:
        return jsonify({'available': False, 'message': message})
    
    existing = User.query.filter_by(username=username).first()
    
    if existing:
        return jsonify({'available': False, 'message': 'Username already taken'})
    
    return jsonify({'available': True, 'message': 'Username available'})


@auth_bp.route('/check-email', methods=['POST'])
def check_email():
    """Check if email is already registered"""
    data = request.get_json()
    email = data.get('email', '').strip()
    
    valid, message = AuthService.validate_email(email)
    
    if not valid:
        return jsonify({'available': False, 'message': message})
    
    existing = User.query.filter_by(email=email).first()
    
    if existing:
        return jsonify({'available': False, 'message': 'Email already registered'})
    
    return jsonify({'available': True, 'message': 'Email available'})
