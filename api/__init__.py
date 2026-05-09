"""
API routes for AJAX operations
"""

from flask import Blueprint, request, jsonify, session
from functools import wraps
from services import AuthService
from services.recommendation_engine import RecommendationEngine
from models import db, Resource, WatchHistory, SavedResource, Feedback
from datetime import datetime

api_bp = Blueprint('api', __name__, url_prefix='/api')


def require_api_auth(f):
    """Decorator to require user authentication for API"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return jsonify({'success': False, 'message': 'Unauthorized'}), 401
        return f(*args, **kwargs)
    return decorated_function


@api_bp.route('/recommendations', methods=['GET'])
@require_api_auth
def get_recommendations():
    """Get personalized recommendations"""
    user_id = session.get('user_id')
    limit = request.args.get('limit', 10, type=int)
    
    try:
        recommendations = RecommendationEngine.get_recommendations(user_id, limit=limit)
        return jsonify({
            'success': True,
            'recommendations': recommendations
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'message': str(e)
        }), 500


@api_bp.route('/resource/<int:resource_id>/track', methods=['POST'])
@require_api_auth
def track_resource(resource_id):
    """Track resource interaction"""
    user_id = session.get('user_id')
    data = request.get_json()
    
    time_spent = data.get('time_spent', 0)
    completion_percentage = data.get('completion_percentage', 0)
    
    try:
        success = RecommendationEngine.track_resource_interaction(
            user_id, resource_id, time_spent, completion_percentage
        )
        
        if success:
            return jsonify({'success': True, 'message': 'Resource tracked successfully'})
        else:
            return jsonify({'success': False, 'message': 'Failed to track resource'}), 400
    
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500


@api_bp.route('/resource/<int:resource_id>/rate', methods=['POST'])
@require_api_auth
def rate_resource(resource_id):
    """Rate a resource"""
    user_id = session.get('user_id')
    data = request.get_json()
    
    rating = data.get('rating')
    review = data.get('review', '')
    
    if not rating or rating < 1 or rating > 5:
        return jsonify({'success': False, 'message': 'Rating must be between 1 and 5'}), 400
    
    try:
        success = RecommendationEngine.rate_resource(user_id, resource_id, rating, review)
        
        if success:
            return jsonify({'success': True, 'message': 'Resource rated successfully'})
        else:
            return jsonify({'success': False, 'message': 'Failed to rate resource'}), 400
    
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500


@api_bp.route('/resource/<int:resource_id>/save', methods=['POST'])
@require_api_auth
def save_resource(resource_id):
    """Save a resource"""
    user_id = session.get('user_id')
    data = request.get_json()
    
    collection = data.get('collection')
    
    try:
        # Check if resource exists
        resource = Resource.query.get(resource_id)
        if not resource:
            return jsonify({'success': False, 'message': 'Resource not found'}), 404
        
        # Check if already saved
        existing = SavedResource.query.filter_by(
            user_id=user_id,
            resource_id=resource_id
        ).first()
        
        if existing:
            return jsonify({'success': False, 'message': 'Resource already saved'}), 400
        
        success = RecommendationEngine.save_resource(user_id, resource_id, collection)
        
        if success:
            return jsonify({'success': True, 'message': 'Resource saved successfully'})
        else:
            return jsonify({'success': False, 'message': 'Failed to save resource'}), 400
    
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500


@api_bp.route('/resource/<int:resource_id>/unsave', methods=['POST'])
@require_api_auth
def unsave_resource(resource_id):
    """Remove a resource from saved"""
    user_id = session.get('user_id')
    
    try:
        success = RecommendationEngine.unsave_resource(user_id, resource_id)
        
        if success:
            return jsonify({'success': True, 'message': 'Resource removed from saved'})
        else:
            return jsonify({'success': False, 'message': 'Failed to remove resource'}), 400
    
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500


@api_bp.route('/resource/<int:resource_id>', methods=['GET'])
@require_api_auth
def get_resource(resource_id):
    """Get resource details"""
    user_id = session.get('user_id')
    
    try:
        resource = Resource.query.get(resource_id)
        
        if not resource:
            return jsonify({'success': False, 'message': 'Resource not found'}), 404
        
        # Check if saved
        is_saved = SavedResource.query.filter_by(
            user_id=user_id,
            resource_id=resource_id
        ).first() is not None
        
        # Check watch history
        watch = WatchHistory.query.filter_by(
            user_id=user_id,
            resource_id=resource_id
        ).first()
        
        return jsonify({
            'success': True,
            'resource': resource.to_dict(),
            'is_saved': is_saved,
            'watch_history': watch.to_dict() if watch else None
        })
    
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500


@api_bp.route('/search', methods=['GET'])
@require_api_auth
def search_resources():
    """Search resources via API"""
    query = request.args.get('q', '').strip()
    resource_type = request.args.get('type', '')
    skill_level = request.args.get('level', '')
    budget = request.args.get('budget', '')
    limit = request.args.get('limit', 10, type=int)
    
    if not query:
        return jsonify({'success': False, 'message': 'Search query required'}), 400
    
    try:
        from sqlalchemy import or_
        
        filters = []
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
        
        resources = Resource.query.filter(*filters).limit(limit).all()
        
        return jsonify({
            'success': True,
            'results': [r.to_dict() for r in resources],
            'count': len(resources)
        })
    
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500


@api_bp.route('/feedback', methods=['POST'])
@require_api_auth
def submit_feedback():
    """Submit feedback on recommendation"""
    user_id = session.get('user_id')
    data = request.get_json()
    
    recommendation_id = data.get('recommendation_id')
    resource_id = data.get('resource_id')
    feedback_type = data.get('feedback_type')
    feedback_text = data.get('feedback_text', '')
    
    if not feedback_type:
        return jsonify({'success': False, 'message': 'Feedback type required'}), 400
    
    try:
        feedback = Feedback(
            user_id=user_id,
            recommendation_id=recommendation_id,
            resource_id=resource_id,
            feedback_type=feedback_type,
            feedback_text=feedback_text
        )
        db.session.add(feedback)
        db.session.commit()
        
        return jsonify({'success': True, 'message': 'Feedback submitted successfully'})
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': str(e)}), 500


@api_bp.route('/user/preferences', methods=['GET', 'POST'])
@require_api_auth
def user_preferences():
    """Get or update user preferences"""
    user_id = session.get('user_id')
    user = AuthService.get_user_by_id(user_id)
    
    if request.method == 'GET':
        if user.preferences:
            return jsonify({
                'success': True,
                'preferences': user.preferences.to_dict()
            })
        else:
            return jsonify({
                'success': False,
                'message': 'No preferences set'
            }), 404
    
    # POST - update preferences
    data = request.get_json()
    
    learning_domain = data.get('learning_domain')
    skill_level = data.get('skill_level')
    budget_category = data.get('budget_category')
    learning_style = data.get('learning_style')
    
    try:
        success, message, preference = AuthService.set_user_preferences(
            user_id, learning_domain, skill_level, budget_category, learning_style
        )
        
        if success:
            return jsonify({
                'success': True,
                'message': message,
                'preferences': preference.to_dict()
            })
        else:
            return jsonify({'success': False, 'message': message}), 400
    
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500


@api_bp.route('/user/profile', methods=['GET'])
@require_api_auth
def user_profile():
    """Get user profile"""
    user_id = session.get('user_id')
    user = AuthService.get_user_by_id(user_id)
    
    return jsonify({
        'success': True,
        'user': user.to_dict()
    })


@api_bp.route('/user/stats', methods=['GET'])
@require_api_auth
def user_stats():
    """Get user learning statistics"""
    user_id = session.get('user_id')
    
    try:
        from models import SkillProgress
        
        total_watched = WatchHistory.query.filter_by(user_id=user_id).count()
        total_saved = SavedResource.query.filter_by(user_id=user_id).count()
        completed = WatchHistory.query.filter_by(user_id=user_id, is_completed=True).count()
        skills = SkillProgress.query.filter_by(user_id=user_id).all()
        
        return jsonify({
            'success': True,
            'stats': {
                'total_watched': total_watched,
                'total_saved': total_saved,
                'completed_resources': completed,
                'total_skills': len(skills),
                'total_hours': sum(s.hours_learned for s in skills),
                'skills': [s.to_dict() for s in skills]
            }
        })
    
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500
