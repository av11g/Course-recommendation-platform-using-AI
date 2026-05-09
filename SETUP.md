# Learning Recommendation System - Setup Guide

## Project Overview

**LearnHub** is a full-stack web application that provides personalized learning resource recommendations based on user preferences, skill level, and learning style. The system uses intelligent recommendation algorithms to suggest videos, courses, GitHub repositories, documentation, and practice platforms.

## Features

✅ User Authentication (Registration & Login)
✅ Personalized Preferences Setup
✅ Intelligent Recommendation Engine
✅ Resource Tracking and History
✅ Save/Bookmark Functionality
✅ Search and Filter System
✅ User Dashboard with Statistics
✅ Learning Progress Tracking
✅ Rating and Feedback System
✅ Responsive UI/UX Design

## Technology Stack

**Frontend:**
- HTML5
- CSS3
- JavaScript (ES6+)
- Bootstrap 5

**Backend:**
- Python 3.8+
- Flask
- Flask-SQLAlchemy
- Werkzeug (Password Hashing)

**Database:**
- MySQL 5.7+

**Tools:**
- pip (Python Package Manager)
- MySQL CLI or GUI Tools

## Project Structure

```
learning-platform/
├── app.py                    # Main Flask application
├── config.py                 # Configuration settings
├── requirements.txt          # Python dependencies
├── database.sql              # MySQL database schema
│
├── models/
│   └── __init__.py          # SQLAlchemy models
│
├── services/
│   ├── __init__.py          # Authentication service
│   └── recommendation_engine.py  # Recommendation algorithm
│
├── routes/
│   ├── __init__.py          # Auth routes
│   └── main.py              # Main application routes
│
├── api/
│   └── __init__.py          # REST API endpoints
│
├── templates/
│   ├── base.html            # Base template
│   ├── auth/
│   │   ├── login.html       # Login page
│   │   └── register.html    # Registration page
│   ├── dashboard.html       # Dashboard page
│   ├── preferences.html     # Preferences page
│   ├── recommendations.html # Recommendations page
│   ├── search.html          # Search page
│   ├── saved.html           # Saved resources page
│   ├── progress.html        # Progress page
│   └── profile.html         # Profile page
│
└── static/
    ├── css/
    │   └── style.css        # Main stylesheet
    └── js/
        └── main.js          # Main JavaScript file
```

## Prerequisites

Before you begin, ensure you have installed:

1. **Python 3.8+** - Download from https://www.python.org/
2. **MySQL 5.7+** - Download from https://www.mysql.com/
3. **pip** - Usually comes with Python
4. **Git** (optional) - For version control

## Installation Steps

### Step 1: Clone/Download Project

```bash
# If using git
git clone <repository-url>
cd learning-platform

# Or manually download and extract the project folder
```

### Step 2: Create Virtual Environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Python Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Set up MySQL Database

**Option A: Using MySQL CLI**

```bash
# Open MySQL command line
mysql -u root -p

# Run the database schema
mysql> SOURCE database.sql;

# Verify database creation
mysql> USE learning_platform;
mysql> SHOW TABLES;
```

**Option B: Using MySQL Workbench or GUI Tool**

1. Open MySQL Workbench
2. Create new connection if needed
3. File → Open SQL Script → Select `database.sql`
4. Execute the script

### Step 5: Configure Environment Variables

Create a `.env` file in the project root:

```env
# Flask Configuration
FLASK_ENV=development
FLASK_DEBUG=True
SECRET_KEY=your-secret-key-here-change-in-production

# MySQL Database
MYSQL_HOST=localhost
MYSQL_USER=root
MYSQL_PASSWORD=your-mysql-password
MYSQL_DB=learning_platform

# API Keys (Optional)
YOUTUBE_API_KEY=your-youtube-api-key
COURSERA_API_KEY=your-coursera-api-key
```

### Step 6: Initialize Database Tables

```bash
# Start Python shell
python

# Run initialization code
from app import create_app, db
app = create_app()
with app.app_context():
    db.create_all()
    print("Database initialized successfully!")
```

### Step 7: Run the Application

```bash
python app.py
```

The application will start at `http://localhost:5000`

## Usage Guide

### First Time Setup

1. **Register Account**
   - Go to http://localhost:5000/auth/register
   - Fill in your details
   - Create account

2. **Set Learning Preferences**
   - Select your learning domain (Python, JavaScript, etc.)
   - Choose skill level (Beginner, Intermediate, Pro)
   - Select budget category (Free, Budget-Friendly, Premium)
   - Choose preferred learning style

3. **View Recommendations**
   - Dashboard shows personalized recommendations
   - Click on resources to view details
   - Save resources for later

### Main Features

**Dashboard:**
- View personalized recommendations
- See learning statistics
- Track recent activity
- Quick access to main features

**Search:**
- Search resources by keyword
- Filter by type, skill level, budget
- Browse results with pagination

**Saved Resources:**
- Organize resources into collections
- Access saved items anytime
- Remove resources when needed

**Progress:**
- Track hours learned
- Monitor skill development
- View completed resources
- Track learning journey

**Profile:**
- Update profile information
- Change learning preferences
- View account settings

## Database Schema

### Main Tables

**users** - User account information
- id, username, email, password_hash, profile information

**user_preferences** - Learning preferences
- user_id, learning_domain, skill_level, budget_category, learning_style

**resources** - Learning resources
- id, resource_type, title, description, url, platform, skill_level, budget_type, rating, duration_hours

**watch_history** - User activity tracking
- user_id, resource_id, time_spent_minutes, completion_percentage, rating, is_completed

**saved_resources** - Bookmarked resources
- user_id, resource_id, saved_at, collection

**recommendations** - Generated recommendations
- user_id, resource_id, recommendation_score, recommendation_reason

**skill_progress** - User skill tracking
- user_id, skill_name, proficiency_level, hours_learned, resources_completed

## API Endpoints

### Authentication
- `POST /auth/register` - Register new user
- `POST /auth/login` - Login user
- `GET /auth/logout` - Logout user
- `POST /auth/check-username` - Check username availability
- `POST /auth/check-email` - Check email availability

### Main Routes
- `GET /` - Home page
- `GET /dashboard` - User dashboard
- `GET /preferences` - Set preferences
- `GET /recommendations` - View recommendations
- `GET /search` - Search resources
- `GET /saved` - Saved resources
- `GET /progress` - Learning progress
- `GET /profile` - User profile

### API Endpoints
- `GET /api/recommendations` - Get recommendations
- `POST /api/resource/<id>/track` - Track resource view
- `POST /api/resource/<id>/rate` - Rate resource
- `POST /api/resource/<id>/save` - Save resource
- `POST /api/resource/<id>/unsave` - Remove from saved
- `GET /api/resource/<id>` - Get resource details
- `GET /api/search` - Search resources
- `POST /api/feedback` - Submit feedback
- `GET /api/user/preferences` - Get user preferences
- `POST /api/user/preferences` - Update preferences
- `GET /api/user/profile` - Get user profile
- `GET /api/user/stats` - Get user statistics

## Recommendation Algorithm

The system uses multiple recommendation strategies:

1. **Exact Match** - Resources matching user's exact preferences (highest priority)
2. **Related Domains** - Resources from related learning areas
3. **Collaborative Filtering** - What similar users liked
4. **Popular Resources** - High-rated resources in user's category

## Troubleshooting

### MySQL Connection Error
```
Error: Can't connect to MySQL server on 'localhost'
```
**Solution:** 
- Ensure MySQL is running
- Check MYSQL_HOST, MYSQL_USER, MYSQL_PASSWORD in .env
- Verify database exists: `SHOW DATABASES;`

### Port 5000 Already in Use
```
Address already in use
```
**Solution:**
- Change port in `app.py`: `app.run(port=5001)`
- Or kill process using port 5000

### Import Errors
```
ModuleNotFoundError: No module named 'flask'
```
**Solution:**
- Activate virtual environment
- Run: `pip install -r requirements.txt`

### Database Not Found
```
OperationalError: (pymysql.err.OperationalError) (1049, "Unknown database")
```
**Solution:**
- Run database.sql in MySQL
- Verify database name in .env matches

## Customization

### Add New Learning Domains

Edit preferences.html:
```html
<option value="Your Domain">Your Domain</option>
```

### Modify Recommendation Algorithm

Edit `services/recommendation_engine.py`:
- Adjust recommendation scores
- Add new recommendation strategies
- Modify weighting factors

### Change Application Theme

Edit `static/css/style.css`:
- Modify CSS variables at top
- Update colors and styling
- Adjust responsive breakpoints

## Deployment

### For Production:

1. Set `FLASK_ENV=production`
2. Use a production WSGI server (Gunicorn, uWSGI)
3. Enable HTTPS
4. Use environment variables for sensitive data
5. Set up database backups
6. Configure logging
7. Use a reverse proxy (Nginx, Apache)

Example with Gunicorn:
```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:8000 app:app
```

## Contributing

To add new features:
1. Create feature branch
2. Make changes
3. Test thoroughly
4. Submit pull request

## Support

For issues or questions:
1. Check troubleshooting section
2. Review code comments
3. Check Flask documentation
4. Review MySQL documentation

## License

This project is provided as-is for educational and commercial use.

## Future Enhancements

- [ ] Email verification
- [ ] Password reset functionality
- [ ] Social login (Google, GitHub)
- [ ] Advanced recommendation ML models
- [ ] Resource reviews and discussions
- [ ] Achievement/badge system
- [ ] Mobile app
- [ ] Real-time notifications
- [ ] API rate limiting
- [ ] Advanced analytics

## Version History

**v1.0.0** - Initial Release
- Basic authentication
- Recommendation engine
- Dashboard and search
- Resource tracking

---

**Last Updated:** 2024
**Version:** 1.0.0
