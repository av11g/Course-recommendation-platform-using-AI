"""
Recommendation engine for personalized learning resources
"""

from models import (
    db, User, UserPreference, Resource, WatchHistory, 
    Recommendation, SavedResource, SkillProgress
)
from datetime import datetime, timedelta
from sqlalchemy import func, and_, or_
import math


class RecommendationEngine:
    """Intelligent recommendation engine for personalized learning"""
    
    @staticmethod
    def get_recommendations(user_id, limit=10):
        """
        Generate personalized recommendations for a user
        
        Args:
            user_id: User ID
            limit: Number of recommendations to return
        
        Returns:
            list: List of recommendation dictionaries with resources
        """
        user = User.query.get(user_id)
        if not user or not user.preferences:
            return []
        
        preferences = user.preferences
        recommendations = []
        
        # Get already watched resources
        watched_ids = db.session.query(WatchHistory.resource_id).filter_by(user_id=user_id).all()
        watched_ids = [r[0] for r in watched_ids]
        
        # Get already saved resources
        saved_ids = db.session.query(SavedResource.resource_id).filter_by(user_id=user_id).all()
        saved_ids = [r[0] for r in saved_ids]
        
        excluded_ids = set(watched_ids + saved_ids)
        
        # Strategy 1: Exact match recommendations (Primary domain, skill level, budget)
        exact_match = RecommendationEngine._get_exact_match_resources(
            preferences, excluded_ids, limit
        )
        recommendations.extend(exact_match)
        
        # Strategy 2: Related domain recommendations (Similar skills)
        if len(recommendations) < limit:
            related = RecommendationEngine._get_related_domain_resources(
                preferences, excluded_ids, limit - len(recommendations)
            )
            recommendations.extend(related)
        
        # Strategy 3: Collaborative filtering (What similar users liked)
        if len(recommendations) < limit:
            collaborative = RecommendationEngine._get_collaborative_recommendations(
                user_id, preferences, excluded_ids, limit - len(recommendations)
            )
            recommendations.extend(collaborative)
        
        # Strategy 4: Popular resources (High-rated resources)
        if len(recommendations) < limit:
            popular = RecommendationEngine._get_popular_resources(
                preferences, excluded_ids, limit - len(recommendations)
            )
            recommendations.extend(popular)
        
        # Sort by score and limit
        recommendations = sorted(recommendations, key=lambda x: x['score'], reverse=True)[:limit]
        
        # Save recommendations to database
        for rec in recommendations:
            existing = Recommendation.query.filter_by(
                user_id=user_id,
                resource_id=rec['resource_id']
            ).first()
            
            if not existing:
                recommendation = Recommendation(
                    user_id=user_id,
                    resource_id=rec['resource_id'],
                    recommendation_score=rec['score'],
                    recommendation_reason=rec['reason']
                )
                db.session.add(recommendation)
        
        try:
            db.session.commit()
        except:
            db.session.rollback()
        
        return recommendations
    
    @staticmethod
    def _get_exact_match_resources(preferences, excluded_ids, limit):
        """Get resources matching user preferences exactly"""
        resources = Resource.query.filter(
            and_(
                Resource.learning_domain == preferences.learning_domain,
                Resource.skill_level == preferences.skill_level,
                Resource.budget_type == preferences.budget_category,
                ~Resource.id.in_(excluded_ids) if excluded_ids else True
            )
        ).limit(limit).all()
        
        return [
            {
                'resource_id': r.id,
                'title': r.title,
                'url': r.url,
                'platform': r.platform,
                'type': r.resource_type,
                'thumbnail': r.thumbnail_url,
                'rating': r.rating,
                'duration': r.duration_hours,
                'score': 1.0,
                'reason': f'Matches your {preferences.learning_domain} {preferences.skill_level} preference'
            }
            for r in resources
        ]
    
    @staticmethod
    def _get_related_domain_resources(preferences, excluded_ids, limit):
        """Get resources from related domains"""
        # Map related domains
        related_domains = {
            'Python': ['Web Development', 'Data Science', 'Machine Learning'],
            'JavaScript': ['Web Development', 'React', 'Node.js'],
            'React': ['JavaScript', 'Web Development', 'Frontend'],
            'Web Development': ['Python', 'JavaScript', 'Django', 'Node.js'],
            'Data Science': ['Python', 'Machine Learning', 'Statistics'],
        }
        
        related = related_domains.get(preferences.learning_domain, [])
        
        resources = Resource.query.filter(
            and_(
                Resource.learning_domain.in_(related),
                Resource.skill_level.in_([preferences.skill_level, 'Beginner']),
                Resource.budget_type.in_([preferences.budget_category, 'Free']),
                ~Resource.id.in_(excluded_ids) if excluded_ids else True
            )
        ).limit(limit).all()
        
        return [
            {
                'resource_id': r.id,
                'title': r.title,
                'url': r.url,
                'platform': r.platform,
                'type': r.resource_type,
                'thumbnail': r.thumbnail_url,
                'rating': r.rating,
                'duration': r.duration_hours,
                'score': 0.8,
                'reason': f'Related to {preferences.learning_domain}'
            }
            for r in resources
        ]
    
    @staticmethod
    def _get_collaborative_recommendations(user_id, preferences, excluded_ids, limit):
        """Get recommendations based on similar users' preferences"""
        # Find similar users (same domain and skill level)
        similar_users = db.session.query(UserPreference.user_id).filter(
            and_(
                UserPreference.learning_domain == preferences.learning_domain,
                UserPreference.skill_level == preferences.skill_level,
                UserPreference.user_id != user_id
            )
        ).limit(5).all()
        
        similar_user_ids = [u[0] for u in similar_users]
        
        if not similar_user_ids:
            return []
        
        # Get resources these users have watched and liked
        resources = db.session.query(
            Resource,
            func.count(WatchHistory.id).label('watch_count'),
            func.avg(WatchHistory.rating).label('avg_rating')
        ).join(
            WatchHistory, Resource.id == WatchHistory.resource_id
        ).filter(
            and_(
                WatchHistory.user_id.in_(similar_user_ids),
                WatchHistory.is_completed == True,
                WatchHistory.rating >= 3,
                ~Resource.id.in_(excluded_ids) if excluded_ids else True
            )
        ).group_by(Resource.id).order_by(func.avg(WatchHistory.rating).desc()).limit(limit).all()
        
        return [
            {
                'resource_id': r[0].id,
                'title': r[0].title,
                'url': r[0].url,
                'platform': r[0].platform,
                'type': r[0].resource_type,
                'thumbnail': r[0].thumbnail_url,
                'rating': r[0].rating,
                'duration': r[0].duration_hours,
                'score': 0.7 + (min(r[2], 5) / 5 * 0.2) if r[2] else 0.7,
                'reason': f'Popular among {preferences.skill_level} learners'
            }
            for r in resources
        ]
    
    @staticmethod
    def _get_popular_resources(preferences, excluded_ids, limit):
        """Get high-rated popular resources"""
        resources = Resource.query.filter(
            and_(
                Resource.budget_type.in_([preferences.budget_category, 'Free']),
                Resource.skill_level.in_([preferences.skill_level, 'Beginner']),
                Resource.rating >= 4.0,
                ~Resource.id.in_(excluded_ids) if excluded_ids else True
            )
        ).order_by(Resource.rating.desc()).limit(limit).all()
        
        return [
            {
                'resource_id': r.id,
                'title': r.title,
                'url': r.url,
                'platform': r.platform,
                'type': r.resource_type,
                'thumbnail': r.thumbnail_url,
                'rating': r.rating,
                'duration': r.duration_hours,
                'score': 0.6 + (r.rating / 5 * 0.3) if r.rating else 0.6,
                'reason': 'Highly rated resource'
            }
            for r in resources
        ]
    
    @staticmethod
    def update_recommendations(user_id):
        """Update recommendations for a user based on new activity"""
        # Clear old recommendations (older than 7 days)
        old_date = datetime.utcnow() - timedelta(days=7)
        Recommendation.query.filter(
            and_(
                Recommendation.user_id == user_id,
                Recommendation.generated_at < old_date,
                Recommendation.is_clicked == False
            )
        ).delete()
        
        db.session.commit()
        
        # Generate new recommendations
        return RecommendationEngine.get_recommendations(user_id)
    
    @staticmethod
    def track_resource_interaction(user_id, resource_id, time_spent=0, completion_percentage=0):
        """
        Track user interaction with a resource
        
        Args:
            user_id: User ID
            resource_id: Resource ID
            time_spent: Time spent in minutes
            completion_percentage: Completion percentage (0-100)
        """
        try:
            history = WatchHistory.query.filter_by(
                user_id=user_id,
                resource_id=resource_id
            ).first()
            
            if history:
                # Update existing history
                history.time_spent_minutes += time_spent
                history.completion_percentage = completion_percentage
                if completion_percentage >= 75:
                    history.is_completed = True
            else:
                # Create new history entry
                history = WatchHistory(
                    user_id=user_id,
                    resource_id=resource_id,
                    time_spent_minutes=time_spent,
                    completion_percentage=completion_percentage,
                    is_completed=(completion_percentage >= 75)
                )
                db.session.add(history)
            
            db.session.commit()
            
            # Update skill progress
            resource = Resource.query.get(resource_id)
            if resource:
                RecommendationEngine._update_skill_progress(user_id, resource)
            
            return True
        except Exception as e:
            db.session.rollback()
            return False
    
    @staticmethod
    def _update_skill_progress(user_id, resource):
        """Update skill progress based on resource learned"""
        if not resource.learning_domain:
            return
        
        skill = SkillProgress.query.filter_by(
            user_id=user_id,
            skill_name=resource.learning_domain
        ).first()
        
        hours_to_add = resource.duration_hours or 1
        
        if skill:
            skill.hours_learned += hours_to_add
            skill.resources_completed += 1
            
            # Update proficiency level based on hours
            if skill.hours_learned >= 100:
                skill.proficiency_level = 'Pro'
            elif skill.hours_learned >= 30:
                skill.proficiency_level = 'Intermediate'
            else:
                skill.proficiency_level = 'Beginner'
        else:
            skill = SkillProgress(
                user_id=user_id,
                skill_name=resource.learning_domain,
                hours_learned=hours_to_add,
                resources_completed=1,
                proficiency_level='Beginner'
            )
            db.session.add(skill)
        
        try:
            db.session.commit()
        except:
            db.session.rollback()
    
    @staticmethod
    def rate_resource(user_id, resource_id, rating, review=None):
        """Rate a resource"""
        try:
            history = WatchHistory.query.filter_by(
                user_id=user_id,
                resource_id=resource_id
            ).first()
            
            if history:
                history.rating = rating
                if review:
                    history.review = review
                db.session.commit()
                return True
        except:
            db.session.rollback()
        
        return False
    
    @staticmethod
    def save_resource(user_id, resource_id, collection=None):
        """Save a resource to user's collection"""
        try:
            existing = SavedResource.query.filter_by(
                user_id=user_id,
                resource_id=resource_id
            ).first()
            
            if existing:
                return False
            
            saved = SavedResource(
                user_id=user_id,
                resource_id=resource_id,
                collection=collection
            )
            db.session.add(saved)
            db.session.commit()
            return True
        except:
            db.session.rollback()
            return False
    
    @staticmethod
    def unsave_resource(user_id, resource_id):
        """Remove a resource from user's saved collection"""
        try:
            SavedResource.query.filter_by(
                user_id=user_id,
                resource_id=resource_id
            ).delete()
            db.session.commit()
            return True
        except:
            db.session.rollback()
            return False
    
    @staticmethod
    def get_user_recommendations(user_id, limit=10):
        """Get stored recommendations for a user"""
        recommendations = Recommendation.query.filter_by(
            user_id=user_id
        ).order_by(
            Recommendation.recommendation_score.desc()
        ).limit(limit).all()
        
        result = []
        for rec in recommendations:
            resource = rec.resource
            result.append({
                'id': rec.id,
                'resource_id': resource.id,
                'title': resource.title,
                'description': resource.description,
                'url': resource.url,
                'platform': resource.platform,
                'type': resource.resource_type,
                'thumbnail': resource.thumbnail_url,
                'rating': resource.rating,
                'duration': resource.duration_hours,
                'score': float(rec.recommendation_score),
                'reason': rec.recommendation_reason
            })
        
        return result
