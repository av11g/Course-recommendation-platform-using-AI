"""
Main application routes for dashboard, preferences, and recommendations
"""

from flask import Blueprint, render_template, request, jsonify, session, redirect, url_for
from routes import login_required
from services import AuthService
from services.recommendation_engine import RecommendationEngine
from models import (
    db, User, Resource, WatchHistory, SavedResource, 
    Recommendation, UserPreference
)
from sqlalchemy import and_, or_
from datetime import datetime

main_bp = Blueprint('main', __name__)


@main_bp.route('/')
def index():
    """Home page"""
    if 'user_id' in session:
        return redirect(url_for('main.dashboard'))
    return redirect(url_for('auth.login'))


@main_bp.route('/preferences', methods=['GET', 'POST'])
@login_required
def preferences():
    """User preferences setup page"""
    user_id = session.get('user_id')
    user = AuthService.get_user_by_id(user_id)
    
    if request.method == 'GET':
        return render_template('preferences.html', user=user)
    
    # POST request - handle preference update
    data = request.get_json() if request.is_json else request.form
    
    learning_domain = data.get('learning_domain', '').strip()
    skill_level = data.get('skill_level', 'Beginner')
    budget_category = data.get('budget_category', 'Free')
    learning_style = data.get('learning_style', '').strip()
    
    if not learning_domain:
        return jsonify({'success': False, 'message': 'Learning domain is required'}), 400
    
    success, message, preference = AuthService.set_user_preferences(
        user_id, learning_domain, skill_level, budget_category, learning_style
    )
    
    if success:
        if request.is_json:
            return jsonify({'success': True, 'message': message, 'redirect': '/dashboard'})
        return redirect(url_for('main.dashboard'))
    else:
        if request.is_json:
            return jsonify({'success': False, 'message': message}), 400
        return render_template('preferences.html', user=user, error=message), 400


@main_bp.route('/dashboard')
@login_required
def dashboard():
    """User dashboard"""
    user_id = session.get('user_id')
    user = AuthService.get_user_by_id(user_id)
    
    if not user:
        return redirect(url_for('auth.logout'))
    
    # Get user preferences
    preferences = user.preferences
    if not preferences:
        return redirect(url_for('main.preferences'))
    
    # Get user statistics
    total_watched = WatchHistory.query.filter_by(user_id=user_id).count()
    total_saved = SavedResource.query.filter_by(user_id=user_id).count()
    completed_resources = WatchHistory.query.filter_by(user_id=user_id, is_completed=True).count()
    
    # Get recommendations
    recommendations = RecommendationEngine.get_recommendations(user_id, limit=6)
    
    # Get recent activity
    recent_activity = WatchHistory.query.filter_by(user_id=user_id).order_by(
        WatchHistory.watched_at.desc()
    ).limit(5).all()
    
    stats = {
        'total_watched': total_watched,
        'total_saved': total_saved,
        'completed_resources': completed_resources,
        'learning_domain': preferences.learning_domain,
        'skill_level': preferences.skill_level
    }
    
    return render_template(
        'dashboard.html',
        user=user,
        preferences=preferences,
        recommendations=recommendations,
        recent_activity=recent_activity,
        stats=stats
    )


@main_bp.route('/recommendations')
@login_required
def recommendations():
    """Recommendations page"""
    user_id = session.get('user_id')
    user = AuthService.get_user_by_id(user_id)
    
    if not user or not user.preferences:
        return redirect(url_for('main.preferences'))
    
    page = request.args.get('page', 1, type=int)
    items_per_page = 12
    
    # Get recommendations
    recommendations = RecommendationEngine.get_recommendations(user_id, limit=100)
    
    # Paginate
    start = (page - 1) * items_per_page
    paginated = recommendations[start:start + items_per_page]
    total_pages = (len(recommendations) + items_per_page - 1) // items_per_page
    
    return render_template(
        'recommendations.html',
        user=user,
        recommendations=paginated,
        page=page,
        total_pages=total_pages
    )


@main_bp.route('/search')
@login_required
def search():
    """Search for resources"""
    user_id = session.get('user_id')
    user = AuthService.get_user_by_id(user_id)
    
    query = request.args.get('q', '').strip()
    resource_type = request.args.get('type', '')
    skill_level = request.args.get('level', '')
    budget = request.args.get('budget', '')
    page = request.args.get('page', 1, type=int)
    
    items_per_page = 12
    
    # Build query
    filters = [Resource.id.notin_(
        db.session.query(WatchHistory.resource_id).filter_by(user_id=user_id)
    )]
    
    if query:
        filters.append(
            or_(
                Resource.title.ilike(f'%{query}%'),
                Resource.description.ilike(f'%{query}%'),
                Resource.learning_domain.ilike(f'%{query}%')
            )
        )
    
    if resource_type:
        filters.append(Resource.resource_type == resource_type)
    
    if skill_level:
        filters.append(Resource.skill_level == skill_level)
    
    if budget:
        filters.append(Resource.budget_type == budget)
    
    # Execute query
    results = Resource.query.filter(*filters).paginate(
        page=page, per_page=items_per_page
    )
    
    return render_template(
        'search.html',
        user=user,
        results=results,
        query=query,
        resource_type=resource_type,
        skill_level=skill_level,
        budget=budget
    )


@main_bp.route('/saved')
@login_required
def saved_resources():
    """User's saved resources"""
    user_id = session.get('user_id')
    user = AuthService.get_user_by_id(user_id)
    
    page = request.args.get('page', 1, type=int)
    collection = request.args.get('collection', None)
    items_per_page = 12
    
    # Get saved resources
    query = SavedResource.query.filter_by(user_id=user_id)
    
    if collection:
        query = query.filter_by(collection=collection)
    
    results = query.order_by(SavedResource.saved_at.desc()).paginate(
        page=page, per_page=items_per_page
    )
    
    return render_template(
        'saved.html',
        user=user,
        results=results,
        collection=collection
    )


@main_bp.route('/profile')
@login_required
def profile():
    """User profile page"""
    user_id = session.get('user_id')
    user = AuthService.get_user_by_id(user_id)
    
    if request.method == 'POST':
        data = request.get_json() if request.is_json else request.form
        
        success, message, updated_user = AuthService.update_user_profile(
            user_id,
            first_name=data.get('first_name'),
            last_name=data.get('last_name'),
            bio=data.get('bio'),
            profile_picture=data.get('profile_picture')
        )
        
        if success:
            return jsonify({'success': True, 'message': message})
        else:
            return jsonify({'success': False, 'message': message}), 400
    
    return render_template('profile.html', user=user)


@main_bp.route('/progress')
@login_required
def progress():
    """Learning progress page"""
    user_id = session.get('user_id')
    user = AuthService.get_user_by_id(user_id)
    
    # Get skill progress
    from models import SkillProgress
    skills = SkillProgress.query.filter_by(user_id=user_id).order_by(
        SkillProgress.hours_learned.desc()
    ).all()
    
    # Get learning statistics
    total_hours = sum(s.hours_learned for s in skills)
    completed_resources = WatchHistory.query.filter_by(
        user_id=user_id, is_completed=True
    ).count()
    
    return render_template(
        'progress.html',
        user=user,
        skills=skills,
        total_hours=total_hours,
        completed_resources=completed_resources
    )
