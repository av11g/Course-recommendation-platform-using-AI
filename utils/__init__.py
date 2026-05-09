"""
Utility functions for the Learning Recommendation System
"""

from datetime import datetime, timedelta
from functools import wraps
from flask import session, redirect, url_for
import re


def login_required(f):
    """Decorator to require user login"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_function


def admin_required(f):
    """Decorator to require admin access"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('auth.login'))
        # Add admin check logic here
        return f(*args, **kwargs)
    return decorated_function


class ValidationUtils:
    """Validation utility functions"""
    
    @staticmethod
    def is_valid_email(email):
        """Validate email format"""
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return bool(re.match(pattern, email))
    
    @staticmethod
    def is_valid_username(username):
        """Validate username format"""
        if len(username) < 3 or len(username) > 100:
            return False
        return bool(re.match(r'^[a-zA-Z0-9_-]+$', username))
    
    @staticmethod
    def is_valid_url(url):
        """Validate URL format"""
        pattern = r'^https?:\/\/.+\..+'
        return bool(re.match(pattern, url))
    
    @staticmethod
    def sanitize_string(text, max_length=None):
        """Sanitize user input string"""
        if not text:
            return ""
        
        # Remove HTML tags
        text = re.sub(r'<[^>]*>', '', text)
        
        # Remove multiple spaces
        text = ' '.join(text.split())
        
        # Limit length if specified
        if max_length:
            text = text[:max_length]
        
        return text.strip()


class DateUtils:
    """Date and time utility functions"""
    
    @staticmethod
    def format_date(date_obj, format='%Y-%m-%d'):
        """Format datetime object to string"""
        if not date_obj:
            return ""
        return date_obj.strftime(format)
    
    @staticmethod
    def parse_date(date_string, format='%Y-%m-%d'):
        """Parse date string to datetime"""
        try:
            return datetime.strptime(date_string, format)
        except ValueError:
            return None
    
    @staticmethod
    def get_relative_time(date_obj):
        """Get human-readable relative time (e.g., '2 hours ago')"""
        if not date_obj:
            return ""
        
        now = datetime.utcnow()
        diff = now - date_obj
        
        seconds = diff.total_seconds()
        minutes = seconds / 60
        hours = minutes / 60
        days = hours / 24
        
        if seconds < 60:
            return "just now"
        elif minutes < 60:
            return f"{int(minutes)} minutes ago"
        elif hours < 24:
            return f"{int(hours)} hours ago"
        elif days < 7:
            return f"{int(days)} days ago"
        elif days < 30:
            return f"{int(days/7)} weeks ago"
        elif days < 365:
            return f"{int(days/30)} months ago"
        else:
            return f"{int(days/365)} years ago"
    
    @staticmethod
    def days_until(date_obj):
        """Get number of days until a date"""
        if not date_obj:
            return None
        
        now = datetime.utcnow()
        diff = date_obj - now
        return max(0, diff.days)


class NumberUtils:
    """Number formatting and calculation utilities"""
    
    @staticmethod
    def format_number(number):
        """Format number with commas"""
        try:
            return "{:,}".format(int(number))
        except (ValueError, TypeError):
            return str(number)
    
    @staticmethod
    def percentage(value, total):
        """Calculate percentage"""
        if total == 0:
            return 0
        return round((value / total) * 100, 2)
    
    @staticmethod
    def round_to(number, decimals=2):
        """Round number to specified decimals"""
        return round(number, decimals)
    
    @staticmethod
    def format_duration(hours):
        """Format duration in hours to readable string"""
        if not hours:
            return "Unknown"
        
        if hours < 1:
            minutes = int(hours * 60)
            return f"{minutes} minutes"
        elif hours < 24:
            return f"{round(hours, 1)} hours"
        else:
            days = hours / 24
            return f"{round(days, 1)} days"


class TextUtils:
    """Text processing utilities"""
    
    @staticmethod
    def truncate(text, length=100, suffix="..."):
        """Truncate text to specified length"""
        if not text:
            return ""
        
        if len(text) <= length:
            return text
        
        return text[:length - len(suffix)] + suffix
    
    @staticmethod
    def slugify(text):
        """Convert text to URL-friendly slug"""
        # Convert to lowercase
        text = text.lower()
        
        # Replace spaces with hyphens
        text = re.sub(r'\s+', '-', text)
        
        # Remove non-alphanumeric characters except hyphens
        text = re.sub(r'[^a-z0-9\-]', '', text)
        
        # Replace multiple hyphens with single hyphen
        text = re.sub(r'-+', '-', text)
        
        return text.strip('-')
    
    @staticmethod
    def extract_keywords(text, min_length=3):
        """Extract keywords from text"""
        if not text:
            return []
        
        # Remove punctuation and convert to lowercase
        words = re.findall(r'\b\w+\b', text.lower())
        
        # Filter by minimum length and remove common words
        common_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for'}
        
        keywords = [w for w in words if len(w) >= min_length and w not in common_words]
        
        return list(set(keywords))


class PaginationUtils:
    """Pagination utility functions"""
    
    @staticmethod
    def calculate_pagination(total_items, page, per_page):
        """Calculate pagination details"""
        total_pages = (total_items + per_page - 1) // per_page
        
        if page < 1:
            page = 1
        if page > total_pages:
            page = total_pages
        
        offset = (page - 1) * per_page
        
        return {
            'page': page,
            'total_pages': total_pages,
            'per_page': per_page,
            'total_items': total_items,
            'offset': offset,
            'has_prev': page > 1,
            'has_next': page < total_pages,
            'prev_page': page - 1 if page > 1 else None,
            'next_page': page + 1 if page < total_pages else None,
        }


class RatingUtils:
    """Rating and scoring utilities"""
    
    @staticmethod
    def calculate_average_rating(ratings):
        """Calculate average rating from list"""
        if not ratings:
            return 0
        
        return round(sum(ratings) / len(ratings), 1)
    
    @staticmethod
    def get_rating_badge(rating):
        """Get badge/color for rating"""
        if rating >= 4.5:
            return "Excellent"
        elif rating >= 4:
            return "Very Good"
        elif rating >= 3.5:
            return "Good"
        elif rating >= 3:
            return "Average"
        elif rating >= 2:
            return "Below Average"
        else:
            return "Poor"
    
    @staticmethod
    def stars_to_rating(stars):
        """Convert star rating to numeric"""
        stars = int(stars) if stars else 0
        return max(1, min(5, stars))


class SearchUtils:
    """Search and filtering utilities"""
    
    @staticmethod
    def build_search_query(query_string, fields):
        """Build search query for database"""
        if not query_string:
            return None
        
        terms = query_string.split()
        conditions = []
        
        for term in terms:
            field_conditions = [f"{field}.ilike('%{term}%')" for field in fields]
            conditions.append(f"({' OR '.join(field_conditions)})")
        
        return " AND ".join(conditions)
    
    @staticmethod
    def highlight_search_term(text, search_term):
        """Highlight search term in text"""
        if not search_term or not text:
            return text
        
        pattern = re.compile(re.escape(search_term), re.IGNORECASE)
        return pattern.sub(f'<mark>{search_term}</mark>', text)


class PerformanceUtils:
    """Performance monitoring utilities"""
    
    @staticmethod
    def measure_time(func):
        """Decorator to measure function execution time"""
        @wraps(func)
        def wrapper(*args, **kwargs):
            start = datetime.utcnow()
            result = func(*args, **kwargs)
            elapsed = (datetime.utcnow() - start).total_seconds()
            print(f"{func.__name__} executed in {elapsed:.3f} seconds")
            return result
        return wrapper
    
    @staticmethod
    def cache_result(expiration_minutes=60):
        """Decorator to cache function results"""
        @wraps(cache_result)
        def wrapper(func):
            cache = {}
            expiration = {}
            
            @wraps(func)
            def inner(*args, **kwargs):
                key = str(args) + str(kwargs)
                now = datetime.utcnow()
                
                if key in cache and now < expiration[key]:
                    return cache[key]
                
                result = func(*args, **kwargs)
                cache[key] = result
                expiration[key] = now + timedelta(minutes=expiration_minutes)
                
                return result
            
            return inner
        return wrapper


class ProgressUtils:
    """Learning progress calculation utilities"""
    
    @staticmethod
    def calculate_progress_percentage(hours_learned, target_hours=100):
        """Calculate progress percentage"""
        percentage = (hours_learned / target_hours) * 100
        return min(100, round(percentage, 1))
    
    @staticmethod
    def get_proficiency_level(hours_learned):
        """Get proficiency level based on hours"""
        if hours_learned >= 100:
            return "Pro"
        elif hours_learned >= 30:
            return "Intermediate"
        else:
            return "Beginner"
    
    @staticmethod
    def estimate_completion_time(total_hours, hours_learned, hours_per_week=5):
        """Estimate weeks until completion"""
        if hours_learned >= total_hours:
            return 0
        
        remaining = total_hours - hours_learned
        weeks = remaining / hours_per_week
        
        return round(weeks, 1)


class RecommendationUtils:
    """Recommendation algorithm utilities"""
    
    @staticmethod
    def score_resource(resource, user_preferences):
        """Score a resource based on user preferences"""
        score = 0
        
        # Domain match
        if resource.learning_domain == user_preferences.learning_domain:
            score += 0.3
        
        # Skill level match
        if resource.skill_level == user_preferences.skill_level:
            score += 0.25
        
        # Budget match
        if resource.budget_type == user_preferences.budget_category:
            score += 0.25
        
        # Rating bonus
        if resource.rating:
            score += (resource.rating / 5) * 0.2
        
        return round(score, 3)
    
    @staticmethod
    def normalize_scores(scores):
        """Normalize scores to 0-1 range"""
        if not scores or all(s == 0 for s in scores):
            return [0] * len(scores)
        
        max_score = max(scores)
        min_score = min(scores)
        
        if max_score == min_score:
            return [1.0] * len(scores)
        
        return [(s - min_score) / (max_score - min_score) for s in scores]


# Export all utilities
__all__ = [
    'login_required',
    'admin_required',
    'ValidationUtils',
    'DateUtils',
    'NumberUtils',
    'TextUtils',
    'PaginationUtils',
    'RatingUtils',
    'SearchUtils',
    'PerformanceUtils',
    'ProgressUtils',
    'RecommendationUtils'
]
