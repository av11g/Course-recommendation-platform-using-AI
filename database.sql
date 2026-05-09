-- Learning Recommendation System Database Schema

-- Create database
CREATE DATABASE IF NOT EXISTS learning_platform;
USE learning_platform;

-- Users table
CREATE TABLE IF NOT EXISTS users (
    id INT PRIMARY KEY AUTO_INCREMENT,
    username VARCHAR(100) UNIQUE NOT NULL,
    email VARCHAR(150) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    first_name VARCHAR(100),
    last_name VARCHAR(100),
    profile_picture VARCHAR(255),
    bio TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    is_active BOOLEAN DEFAULT TRUE,
    INDEX idx_username (username),
    INDEX idx_email (email)
);

-- User preferences table
CREATE TABLE IF NOT EXISTS user_preferences (
    id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT NOT NULL UNIQUE,
    learning_domain VARCHAR(100) NOT NULL,
    skill_level ENUM('Beginner', 'Intermediate', 'Pro') DEFAULT 'Beginner',
    budget_category ENUM('Free', 'Budget-Friendly', 'Premium') DEFAULT 'Free',
    learning_style VARCHAR(100),
    preferred_languages JSON,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_skill_level (skill_level),
    INDEX idx_budget (budget_category)
);

-- Resources table
CREATE TABLE IF NOT EXISTS resources (
    id INT PRIMARY KEY AUTO_INCREMENT,
    resource_type ENUM('Video', 'Course', 'GitHub', 'Documentation', 'Practice') NOT NULL,
    title VARCHAR(255) NOT NULL,
    description LONGTEXT,
    url VARCHAR(500) UNIQUE NOT NULL,
    platform VARCHAR(100),
    skill_level ENUM('Beginner', 'Intermediate', 'Pro'),
    budget_type ENUM('Free', 'Budget-Friendly', 'Premium'),
    learning_domain VARCHAR(100),
    rating DECIMAL(3,1),
    duration_hours DECIMAL(6,2),
    thumbnail_url VARCHAR(500),
    external_id VARCHAR(255),
    source_platform VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_resource_type (resource_type),
    INDEX idx_domain (learning_domain),
    INDEX idx_skill_level (skill_level),
    INDEX idx_budget (budget_type)
);

-- Resource keywords/tags
CREATE TABLE IF NOT EXISTS resource_keywords (
    id INT PRIMARY KEY AUTO_INCREMENT,
    resource_id INT NOT NULL,
    keyword VARCHAR(100) NOT NULL,
    FOREIGN KEY (resource_id) REFERENCES resources(id) ON DELETE CASCADE,
    INDEX idx_keyword (keyword),
    INDEX idx_resource_id (resource_id)
);

-- Watch history/Learning activity
CREATE TABLE IF NOT EXISTS watch_history (
    id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT NOT NULL,
    resource_id INT NOT NULL,
    time_spent_minutes INT DEFAULT 0,
    completion_percentage DECIMAL(5,2) DEFAULT 0,
    rating INT,
    review TEXT,
    watched_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    is_completed BOOLEAN DEFAULT FALSE,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (resource_id) REFERENCES resources(id) ON DELETE CASCADE,
    INDEX idx_user_id (user_id),
    INDEX idx_resource_id (resource_id),
    INDEX idx_watched_at (watched_at)
);

-- Saved resources table
CREATE TABLE IF NOT EXISTS saved_resources (
    id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT NOT NULL,
    resource_id INT NOT NULL,
    saved_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    is_bookmarked BOOLEAN DEFAULT TRUE,
    collection VARCHAR(100),
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (resource_id) REFERENCES resources(id) ON DELETE CASCADE,
    UNIQUE KEY unique_save (user_id, resource_id),
    INDEX idx_user_id (user_id),
    INDEX idx_collection (collection)
);

-- Recommendations table (for storing generated recommendations)
CREATE TABLE IF NOT EXISTS recommendations (
    id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT NOT NULL,
    resource_id INT NOT NULL,
    recommendation_score DECIMAL(5,3),
    recommendation_reason VARCHAR(255),
    generated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    is_clicked BOOLEAN DEFAULT FALSE,
    clicked_at TIMESTAMP NULL,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (resource_id) REFERENCES resources(id) ON DELETE CASCADE,
    INDEX idx_user_id (user_id),
    INDEX idx_score (recommendation_score),
    INDEX idx_generated_at (generated_at)
);

-- User skill progress
CREATE TABLE IF NOT EXISTS skill_progress (
    id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT NOT NULL,
    skill_name VARCHAR(100) NOT NULL,
    proficiency_level ENUM('Beginner', 'Intermediate', 'Pro') DEFAULT 'Beginner',
    hours_learned INT DEFAULT 0,
    resources_completed INT DEFAULT 0,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    UNIQUE KEY unique_skill (user_id, skill_name),
    INDEX idx_user_id (user_id)
);

-- Feedback table (for improving recommendations)
CREATE TABLE IF NOT EXISTS feedback (
    id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT NOT NULL,
    recommendation_id INT,
    resource_id INT,
    feedback_type ENUM('Relevant', 'Not Relevant', 'Quality', 'Outdated', 'Other'),
    feedback_text TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (recommendation_id) REFERENCES recommendations(id) ON DELETE SET NULL,
    FOREIGN KEY (resource_id) REFERENCES resources(id) ON DELETE SET NULL,
    INDEX idx_user_id (user_id)
);

-- Create indexes for better performance
CREATE INDEX idx_users_active ON users(is_active, created_at);
CREATE INDEX idx_resources_domain_level ON resources(learning_domain, skill_level);
CREATE INDEX idx_watch_history_user_date ON watch_history(user_id, watched_at DESC);
CREATE INDEX idx_recommendations_user_score ON recommendations(user_id, recommendation_score DESC);

-- Insert sample resources for testing
INSERT INTO resources (resource_type, title, description, url, platform, skill_level, budget_type, learning_domain, rating, duration_hours, source_platform) 
VALUES 
('Video', 'Python Basics Tutorial', 'Learn Python fundamentals from scratch', 'https://youtube.com/watch?v=python-basics', 'YouTube', 'Beginner', 'Free', 'Python', 4.5, 2.5, 'YouTube'),
('Video', 'Advanced Python OOP', 'Deep dive into Object-Oriented Programming', 'https://youtube.com/watch?v=python-oop', 'YouTube', 'Pro', 'Free', 'Python', 4.8, 3.0, 'YouTube'),
('Course', 'Python for Data Science', 'Comprehensive course on Python for data analysis', 'https://coursera.org/python-datascience', 'Coursera', 'Intermediate', 'Budget-Friendly', 'Python', 4.6, 40.0, 'Coursera'),
('GitHub', 'Awesome Python Projects', 'Collection of beginner-friendly Python projects', 'https://github.com/awesome-python-projects', 'GitHub', 'Beginner', 'Free', 'Python', 4.4, 0, 'GitHub'),
('Video', 'Flask Web Framework Tutorial', 'Build web applications with Flask', 'https://youtube.com/watch?v=flask-tutorial', 'YouTube', 'Intermediate', 'Free', 'Web Development', 4.7, 3.5, 'YouTube'),
('Course', 'Full Stack Web Development', 'Complete web development bootcamp', 'https://udemy.com/fullstack-dev', 'Udemy', 'Intermediate', 'Premium', 'Web Development', 4.7, 50.0, 'Udemy'),
('Documentation', 'Flask Official Documentation', 'Official Flask documentation and guides', 'https://flask.palletsprojects.com', 'Flask', 'Intermediate', 'Free', 'Web Development', 4.5, 0, 'Official'),
('Practice', 'LeetCode Python Problems', 'Practice Python algorithms and data structures', 'https://leetcode.com/explore/python', 'LeetCode', 'Beginner', 'Budget-Friendly', 'Python', 4.3, 0, 'LeetCode'),
('Video', 'JavaScript ES6 Features', 'Learn modern JavaScript features', 'https://youtube.com/watch?v=js-es6', 'YouTube', 'Intermediate', 'Free', 'JavaScript', 4.6, 2.0, 'YouTube'),
('Course', 'React.js Complete Guide', 'Master React for building modern web UIs', 'https://udemy.com/react-complete', 'Udemy', 'Intermediate', 'Premium', 'JavaScript', 4.8, 40.0, 'Udemy');
