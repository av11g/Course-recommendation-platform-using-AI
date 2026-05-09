"""
Database models for the Learning Recommendation System
"""

from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()


class User(db.Model):
    """User model"""
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True, nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    first_name = db.Column(db.String(100))
    last_name = db.Column(db.String(100))
    profile_picture = db.Column(db.String(255))
    bio = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True)
    
    # Relationships
    preferences = db.relationship('UserPreference', backref='user', uselist=False, cascade='all, delete-orphan')
    watch_history = db.relationship('WatchHistory', backref='user', cascade='all, delete-orphan')
    saved_resources = db.relationship('SavedResource', backref='user', cascade='all, delete-orphan')
    recommendations = db.relationship('Recommendation', backref='user', cascade='all, delete-orphan')
    skill_progress = db.relationship('SkillProgress', backref='user', cascade='all, delete-orphan')
    feedback = db.relationship('Feedback', backref='user', cascade='all, delete-orphan')
    
    def set_password(self, password):
        """Hash and set password"""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """Check if password matches hash"""
        return check_password_hash(self.password_hash, password)
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'first_name': self.first_name,
            'last_name': self.last_name,
            'profile_picture': self.profile_picture,
            'created_at': self.created_at.isoformat()
        }
    
    def __repr__(self):
        return f'<User {self.username}>'


class UserPreference(db.Model):
    """User learning preferences"""
    __tablename__ = 'user_preferences'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, unique=True)
    learning_domain = db.Column(db.String(100), nullable=False)
    skill_level = db.Column(db.String(50), default='Beginner')  # Beginner, Intermediate, Pro
    budget_category = db.Column(db.String(50), default='Free')  # Free, Budget-Friendly, Premium
    learning_style = db.Column(db.String(100))
    preferred_languages = db.Column(db.JSON)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'learning_domain': self.learning_domain,
            'skill_level': self.skill_level,
            'budget_category': self.budget_category,
            'learning_style': self.learning_style,
            'preferred_languages': self.preferred_languages
        }
    
    def __repr__(self):
        return f'<UserPreference {self.user_id}>'


class Resource(db.Model):
    """Learning resources"""
    __tablename__ = 'resources'
    
    id = db.Column(db.Integer, primary_key=True)
    resource_type = db.Column(db.String(50), nullable=False)  # Video, Course, GitHub, Documentation, Practice
    title = db.Column(db.String(255), nullable=False)
    description = db.Column(db.Text)
    url = db.Column(db.String(500), unique=True, nullable=False)
    platform = db.Column(db.String(100))
    skill_level = db.Column(db.String(50))
    budget_type = db.Column(db.String(50))
    learning_domain = db.Column(db.String(100))
    rating = db.Column(db.Float)
    duration_hours = db.Column(db.Float)
    thumbnail_url = db.Column(db.String(500))
    external_id = db.Column(db.String(255))
    source_platform = db.Column(db.String(100))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    keywords = db.relationship('ResourceKeyword', backref='resource', cascade='all, delete-orphan')
    watch_history = db.relationship('WatchHistory', backref='resource', cascade='all, delete-orphan')
    saved_by = db.relationship('SavedResource', backref='resource', cascade='all, delete-orphan')
    recommendations = db.relationship('Recommendation', backref='resource', cascade='all, delete-orphan')
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            'id': self.id,
            'resource_type': self.resource_type,
            'title': self.title,
            'description': self.description,
            'url': self.url,
            'platform': self.platform,
            'skill_level': self.skill_level,
            'budget_type': self.budget_type,
            'learning_domain': self.learning_domain,
            'rating': float(self.rating) if self.rating else None,
            'duration_hours': float(self.duration_hours) if self.duration_hours else None,
            'thumbnail_url': self.thumbnail_url,
            'source_platform': self.source_platform
        }
    
    def __repr__(self):
        return f'<Resource {self.title}>'


class ResourceKeyword(db.Model):
    """Keywords/tags for resources"""
    __tablename__ = 'resource_keywords'
    
    id = db.Column(db.Integer, primary_key=True)
    resource_id = db.Column(db.Integer, db.ForeignKey('resources.id'), nullable=False)
    keyword = db.Column(db.String(100), nullable=False)
    
    def __repr__(self):
        return f'<ResourceKeyword {self.keyword}>'


class WatchHistory(db.Model):
    """User watch/learning history"""
    __tablename__ = 'watch_history'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    resource_id = db.Column(db.Integer, db.ForeignKey('resources.id'), nullable=False)
    time_spent_minutes = db.Column(db.Integer, default=0)
    completion_percentage = db.Column(db.Float, default=0)
    rating = db.Column(db.Integer)
    review = db.Column(db.Text)
    watched_at = db.Column(db.DateTime, default=datetime.utcnow)
    is_completed = db.Column(db.Boolean, default=False)
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'resource_id': self.resource_id,
            'time_spent_minutes': self.time_spent_minutes,
            'completion_percentage': self.completion_percentage,
            'rating': self.rating,
            'is_completed': self.is_completed,
            'watched_at': self.watched_at.isoformat()
        }
    
    def __repr__(self):
        return f'<WatchHistory {self.user_id}:{self.resource_id}>'


class SavedResource(db.Model):
    """User saved resources/bookmarks"""
    __tablename__ = 'saved_resources'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    resource_id = db.Column(db.Integer, db.ForeignKey('resources.id'), nullable=False)
    saved_at = db.Column(db.DateTime, default=datetime.utcnow)
    is_bookmarked = db.Column(db.Boolean, default=True)
    collection = db.Column(db.String(100))
    
    db.UniqueConstraint('user_id', 'resource_id', name='unique_save')
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'resource_id': self.resource_id,
            'saved_at': self.saved_at.isoformat(),
            'collection': self.collection
        }
    
    def __repr__(self):
        return f'<SavedResource {self.user_id}:{self.resource_id}>'


class Recommendation(db.Model):
    """Generated recommendations"""
    __tablename__ = 'recommendations'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    resource_id = db.Column(db.Integer, db.ForeignKey('resources.id'), nullable=False)
    recommendation_score = db.Column(db.Float)
    recommendation_reason = db.Column(db.String(255))
    generated_at = db.Column(db.DateTime, default=datetime.utcnow)
    is_clicked = db.Column(db.Boolean, default=False)
    clicked_at = db.Column(db.DateTime)
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'resource_id': self.resource_id,
            'recommendation_score': float(self.recommendation_score) if self.recommendation_score else None,
            'recommendation_reason': self.recommendation_reason,
            'generated_at': self.generated_at.isoformat()
        }
    
    def __repr__(self):
        return f'<Recommendation {self.user_id}:{self.resource_id}>'


class SkillProgress(db.Model):
    """User skill progress tracking"""
    __tablename__ = 'skill_progress'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    skill_name = db.Column(db.String(100), nullable=False)
    proficiency_level = db.Column(db.String(50), default='Beginner')
    hours_learned = db.Column(db.Integer, default=0)
    resources_completed = db.Column(db.Integer, default=0)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    db.UniqueConstraint('user_id', 'skill_name', name='unique_skill')
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'skill_name': self.skill_name,
            'proficiency_level': self.proficiency_level,
            'hours_learned': self.hours_learned,
            'resources_completed': self.resources_completed
        }
    
    def __repr__(self):
        return f'<SkillProgress {self.user_id}:{self.skill_name}>'


class Feedback(db.Model):
    """User feedback on recommendations"""
    __tablename__ = 'feedback'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    recommendation_id = db.Column(db.Integer, db.ForeignKey('recommendations.id', ondelete='SET NULL'))
    resource_id = db.Column(db.Integer, db.ForeignKey('resources.id', ondelete='SET NULL'))
    feedback_type = db.Column(db.String(50))  # Relevant, Not Relevant, Quality, Outdated, Other
    feedback_text = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'feedback_type': self.feedback_type,
            'created_at': self.created_at.isoformat()
        }
    
    def __repr__(self):
        return f'<Feedback {self.user_id}>'
