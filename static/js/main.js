/**
 * Learning Recommendation System - Main JavaScript
 */

// Global configuration
const API_BASE = '/api';
const DEFAULT_HEADERS = {
    'Content-Type': 'application/json'
};

/**
 * Fetch API wrapper with error handling
 */
async function apiCall(method, endpoint, data = null) {
    try {
        const options = {
            method: method,
            headers: DEFAULT_HEADERS
        };
        
        if (data && (method === 'POST' || method === 'PUT')) {
            options.body = JSON.stringify(data);
        }
        
        const response = await fetch(`${API_BASE}${endpoint}`, options);
        const result = await response.json();
        
        if (!response.ok) {
            throw new Error(result.message || `HTTP ${response.status}`);
        }
        
        return result;
    } catch (error) {
        console.error('API Error:', error);
        throw error;
    }
}

/**
 * Show notification toast
 */
function showNotification(message, type = 'success', duration = 3000) {
    const alertClass = type === 'error' ? 'danger' : type;
    const alertHtml = `
        <div class="alert alert-${alertClass} alert-dismissible fade show alert-floating" role="alert">
            ${message}
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        </div>
    `;
    
    const alertContainer = document.body;
    alertContainer.insertAdjacentHTML('afterbegin', alertHtml);
    
    const alert = alertContainer.querySelector('.alert-floating');
    setTimeout(() => {
        if (alert) {
            alert.remove();
        }
    }, duration);
}

/**
 * Load recommendations via API
 */
async function loadRecommendations(limit = 10) {
    try {
        const result = await apiCall('GET', `/recommendations?limit=${limit}`);
        if (result.success) {
            return result.recommendations;
        }
    } catch (error) {
        showNotification('Failed to load recommendations', 'error');
    }
    return [];
}

/**
 * Track resource interaction
 */
async function trackResource(resourceId, timeSpent = 0, completionPercentage = 0) {
    try {
        const result = await apiCall('POST', `/resource/${resourceId}/track`, {
            time_spent: timeSpent,
            completion_percentage: completionPercentage
        });
        
        if (result.success) {
            showNotification('Resource tracked successfully', 'success');
            return true;
        }
    } catch (error) {
        console.error('Failed to track resource:', error);
    }
    return false;
}

/**
 * Rate a resource
 */
async function rateResource(resourceId, rating, review = '') {
    try {
        if (rating < 1 || rating > 5) {
            showNotification('Rating must be between 1 and 5', 'error');
            return false;
        }
        
        const result = await apiCall('POST', `/resource/${resourceId}/rate`, {
            rating: rating,
            review: review
        });
        
        if (result.success) {
            showNotification('Resource rated successfully', 'success');
            return true;
        }
    } catch (error) {
        showNotification('Failed to rate resource', 'error');
    }
    return false;
}

/**
 * Save a resource
 */
async function saveResource(resourceId, collection = null) {
    try {
        const result = await apiCall('POST', `/resource/${resourceId}/save`, {
            collection: collection
        });
        
        if (result.success) {
            showNotification('Resource saved successfully!', 'success');
            return true;
        } else {
            showNotification(result.message || 'Failed to save resource', 'error');
        }
    } catch (error) {
        showNotification('Error saving resource', 'error');
    }
    return false;
}

/**
 * Unsave a resource
 */
async function unsaveResource(resourceId) {
    try {
        const result = await apiCall('POST', `/resource/${resourceId}/unsave`);
        
        if (result.success) {
            showNotification('Resource removed from saved', 'success');
            return true;
        }
    } catch (error) {
        showNotification('Failed to remove resource', 'error');
    }
    return false;
}

/**
 * Get resource details
 */
async function getResource(resourceId) {
    try {
        const result = await apiCall('GET', `/resource/${resourceId}`);
        if (result.success) {
            return result.resource;
        }
    } catch (error) {
        showNotification('Failed to load resource', 'error');
    }
    return null;
}

/**
 * Search resources
 */
async function searchResources(query, filters = {}) {
    try {
        const params = new URLSearchParams({
            q: query,
            ...filters
        });
        
        const result = await apiCall('GET', `/search?${params.toString()}`);
        if (result.success) {
            return result.results;
        }
    } catch (error) {
        showNotification('Search failed', 'error');
    }
    return [];
}

/**
 * Submit feedback on recommendation
 */
async function submitFeedback(recommendationId, feedbackType, feedbackText = '') {
    try {
        const result = await apiCall('POST', '/feedback', {
            recommendation_id: recommendationId,
            feedback_type: feedbackType,
            feedback_text: feedbackText
        });
        
        if (result.success) {
            showNotification('Thank you for your feedback!', 'success');
            return true;
        }
    } catch (error) {
        showNotification('Failed to submit feedback', 'error');
    }
    return false;
}

/**
 * Get user preferences
 */
async function getUserPreferences() {
    try {
        const result = await apiCall('GET', '/user/preferences');
        if (result.success) {
            return result.preferences;
        }
    } catch (error) {
        console.error('Failed to get preferences:', error);
    }
    return null;
}

/**
 * Update user preferences
 */
async function updateUserPreferences(preferences) {
    try {
        const result = await apiCall('POST', '/user/preferences', preferences);
        
        if (result.success) {
            showNotification('Preferences updated successfully', 'success');
            return result.preferences;
        }
    } catch (error) {
        showNotification('Failed to update preferences', 'error');
    }
    return null;
}

/**
 * Get user profile
 */
async function getUserProfile() {
    try {
        const result = await apiCall('GET', '/user/profile');
        if (result.success) {
            return result.user;
        }
    } catch (error) {
        console.error('Failed to get profile:', error);
    }
    return null;
}

/**
 * Get user statistics
 */
async function getUserStats() {
    try {
        const result = await apiCall('GET', '/user/stats');
        if (result.success) {
            return result.stats;
        }
    } catch (error) {
        console.error('Failed to get statistics:', error);
    }
    return null;
}

/**
 * Format date to readable format
 */
function formatDate(dateString) {
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', {
        year: 'numeric',
        month: 'short',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
    });
}

/**
 * Format duration in hours
 */
function formatDuration(hours) {
    if (!hours) return 'Unknown';
    if (hours < 1) return `${Math.round(hours * 60)} min`;
    return `${hours} hours`;
}

/**
 * Generate star rating HTML
 */
function generateStarRating(rating, interactive = false) {
    if (!rating) return '';
    
    let html = '';
    const fullStars = Math.floor(rating);
    const hasHalfStar = rating % 1 !== 0;
    
    for (let i = 0; i < 5; i++) {
        if (i < fullStars) {
            html += '<i class="fas fa-star text-warning"></i>';
        } else if (i === fullStars && hasHalfStar) {
            html += '<i class="fas fa-star-half-alt text-warning"></i>';
        } else {
            html += '<i class="far fa-star text-warning"></i>';
        }
    }
    
    return html;
}

/**
 * Initialize event listeners on DOM ready
 */
document.addEventListener('DOMContentLoaded', function() {
    // Initialize tooltips
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.map(function(tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });
    
    // Initialize popovers
    const popoverTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="popover"]'));
    popoverTriggerList.map(function(popoverTriggerEl) {
        return new bootstrap.Popover(popoverTriggerEl);
    });
    
    // Add smooth scrolling to anchor links
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function(e) {
            const href = this.getAttribute('href');
            if (href !== '#' && document.querySelector(href)) {
                e.preventDefault();
                document.querySelector(href).scrollIntoView({
                    behavior: 'smooth',
                    block: 'start'
                });
            }
        });
    });
});

/**
 * Add floating alert styles dynamically
 */
const style = document.createElement('style');
style.textContent = `
    .alert-floating {
        position: fixed;
        top: 100px;
        right: 20px;
        max-width: 400px;
        z-index: 9999;
        animation: slideIn 0.3s ease-out;
    }
    
    @keyframes slideIn {
        from {
            transform: translateX(500px);
            opacity: 0;
        }
        to {
            transform: translateX(0);
            opacity: 1;
        }
    }
    
    @media (max-width: 768px) {
        .alert-floating {
            left: 10px;
            right: 10px;
            max-width: none;
        }
    }
`;
document.head.appendChild(style);

// Export functions for use in HTML
window.apiCall = apiCall;
window.showNotification = showNotification;
window.loadRecommendations = loadRecommendations;
window.trackResource = trackResource;
window.rateResource = rateResource;
window.saveResource = saveResource;
window.unsaveResource = unsaveResource;
window.getResource = getResource;
window.searchResources = searchResources;
window.submitFeedback = submitFeedback;
window.getUserPreferences = getUserPreferences;
window.updateUserPreferences = updateUserPreferences;
window.getUserProfile = getUserProfile;
window.getUserStats = getUserStats;
window.formatDate = formatDate;
window.formatDuration = formatDuration;
window.generateStarRating = generateStarRating;
