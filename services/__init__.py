"""
Authentication service for user registration and login
"""

from models import db, User, UserPreference
from datetime import datetime
from sqlalchemy.exc import IntegrityError
import re


class AuthService:
    """Service for authentication operations"""
    
    @staticmethod
    def validate_username(username):
        """Validate username format"""
        if len(username) < 3 or len(username) > 100:
            return False, "Username must be between 3 and 100 characters"
        if not re.match(r'^[a-zA-Z0-9_-]+$', username):
            return False, "Username can only contain letters, numbers, underscores, and hyphens"
        return True, ""
    
    @staticmethod
    def validate_email(email):
        """Validate email format"""
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(pattern, email):
            return False, "Invalid email format"
        return True, ""
    
    @staticmethod
    def validate_password(password):
        """Validate password strength"""
        if len(password) < 6:
            return False, "Password must be at least 6 characters"
        if len(password) > 255:
            return False, "Password is too long"
        return True, ""
    
    @staticmethod
    def register_user(username, email, password, first_name="", last_name=""):
        """
        Register a new user
        
        Args:
            username: Username for the account
            email: Email address
            password: Password (will be hashed)
            first_name: First name (optional)
            last_name: Last name (optional)
        
        Returns:
            tuple: (success: bool, message: str, user: User or None)
        """
        # Validation
        valid_username, msg = AuthService.validate_username(username)
        if not valid_username:
            return False, msg, None
        
        valid_email, msg = AuthService.validate_email(email)
        if not valid_email:
            return False, msg, None
        
        valid_password, msg = AuthService.validate_password(password)
        if not valid_password:
            return False, msg, None
        
        # Check if user already exists
        existing_user = User.query.filter_by(username=username).first()
        if existing_user:
            return False, "Username already exists", None
        
        existing_email = User.query.filter_by(email=email).first()
        if existing_email:
            return False, "Email already registered", None
        
        try:
            # Create new user
            user = User(
                username=username,
                email=email,
                first_name=first_name,
                last_name=last_name
            )
            user.set_password(password)
            
            db.session.add(user)
            db.session.commit()
            
            return True, "User registered successfully", user
        
        except IntegrityError as e:
            db.session.rollback()
            return False, "Database error: User could not be created", None
        except Exception as e:
            db.session.rollback()
            return False, f"Error: {str(e)}", None
    
    @staticmethod
    def login_user(username, password):
        """
        Authenticate user with username and password
        
        Args:
            username: Username or email
            password: Password
        
        Returns:
            tuple: (success: bool, message: str, user: User or None)
        """
        # Find user by username or email
        user = User.query.filter(
            (User.username == username) | (User.email == username)
        ).first()
        
        if not user:
            return False, "Invalid username or password", None
        
        if not user.is_active:
            return False, "Account is inactive", None
        
        if not user.check_password(password):
            return False, "Invalid username or password", None
        
        return True, "Login successful", user
    
    @staticmethod
    def set_user_preferences(user_id, learning_domain, skill_level, budget_category, learning_style):
        """
        Set or update user preferences
        
        Args:
            user_id: User ID
            learning_domain: Learning domain (Python, JavaScript, etc.)
            skill_level: Skill level (Beginner, Intermediate, Pro)
            budget_category: Budget category (Free, Budget-Friendly, Premium)
            learning_style: Preferred learning style
        
        Returns:
            tuple: (success: bool, message: str, preference: UserPreference or None)
        """
        try:
            user = User.query.get(user_id)
            if not user:
                return False, "User not found", None
            
            # Check if preference exists
            preference = UserPreference.query.filter_by(user_id=user_id).first()
            
            if preference:
                # Update existing preference
                preference.learning_domain = learning_domain
                preference.skill_level = skill_level
                preference.budget_category = budget_category
                preference.learning_style = learning_style
                preference.updated_at = datetime.utcnow()
            else:
                # Create new preference
                preference = UserPreference(
                    user_id=user_id,
                    learning_domain=learning_domain,
                    skill_level=skill_level,
                    budget_category=budget_category,
                    learning_style=learning_style
                )
                db.session.add(preference)
            
            db.session.commit()
            return True, "Preferences saved successfully", preference
        
        except Exception as e:
            db.session.rollback()
            return False, f"Error: {str(e)}", None
    
    @staticmethod
    def update_user_profile(user_id, first_name=None, last_name=None, bio=None, profile_picture=None):
        """
        Update user profile information
        
        Args:
            user_id: User ID
            first_name: First name (optional)
            last_name: Last name (optional)
            bio: User bio (optional)
            profile_picture: Profile picture URL (optional)
        
        Returns:
            tuple: (success: bool, message: str, user: User or None)
        """
        try:
            user = User.query.get(user_id)
            if not user:
                return False, "User not found", None
            
            if first_name is not None:
                user.first_name = first_name
            if last_name is not None:
                user.last_name = last_name
            if bio is not None:
                user.bio = bio
            if profile_picture is not None:
                user.profile_picture = profile_picture
            
            user.updated_at = datetime.utcnow()
            db.session.commit()
            
            return True, "Profile updated successfully", user
        
        except Exception as e:
            db.session.rollback()
            return False, f"Error: {str(e)}", None
    
    @staticmethod
    def get_user_by_id(user_id):
        """Get user by ID"""
        return User.query.get(user_id)
    
    @staticmethod
    def get_user_by_username(username):
        """Get user by username"""
        return User.query.filter_by(username=username).first()
    
    @staticmethod
    def get_user_by_email(email):
        """Get user by email"""
        return User.query.filter_by(email=email).first()
