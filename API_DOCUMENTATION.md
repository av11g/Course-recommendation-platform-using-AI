# API Documentation - Learning Recommendation System

## Base URL
```
http://localhost:5000/api
```

## Authentication
All API endpoints require user session authentication (except `/auth/` routes).

## Response Format
All responses are in JSON format:

### Success Response
```json
{
  "success": true,
  "data": {},
  "message": "Operation successful"
}
```

### Error Response
```json
{
  "success": false,
  "message": "Error description"
}
```

---

## Authentication Endpoints

### 1. Register User
**Endpoint:** `POST /auth/register`

**Request:**
```json
{
  "username": "johndoe",
  "email": "john@example.com",
  "password": "secure_password",
  "first_name": "John",
  "last_name": "Doe"
}
```

**Response:**
```json
{
  "success": true,
  "message": "User registered successfully",
  "redirect": "/preferences"
}
```

**Validation Rules:**
- Username: 3-100 characters, alphanumeric + underscore/hyphen
- Email: Valid email format
- Password: Minimum 6 characters
- First/Last name: Optional

---

### 2. Login User
**Endpoint:** `POST /auth/login`

**Request:**
```json
{
  "username": "johndoe",
  "password": "secure_password"
}
```

**Response:**
```json
{
  "success": true,
  "message": "Login successful",
  "redirect": "/dashboard"
}
```

---

### 3. Logout User
**Endpoint:** `GET /auth/logout`

**Response:**
```json
{
  "success": true,
  "message": "Logged out successfully"
}
```

---

### 4. Check Username Availability
**Endpoint:** `POST /auth/check-username`

**Request:**
```json
{
  "username": "johndoe"
}
```

**Response:**
```json
{
  "available": true,
  "message": "Username available"
}
```

---

### 5. Check Email Availability
**Endpoint:** `POST /auth/check-email`

**Request:**
```json
{
  "email": "john@example.com"
}
```

**Response:**
```json
{
  "available": true,
  "message": "Email available"
}
```

---

## Recommendation Endpoints

### 1. Get Recommendations
**Endpoint:** `GET /api/recommendations?limit=10`

**Parameters:**
- `limit` (optional): Number of recommendations (default: 10, max: 100)

**Response:**
```json
{
  "success": true,
  "recommendations": [
    {
      "resource_id": 1,
      "title": "Python Basics Tutorial",
      "url": "https://youtube.com/...",
      "platform": "YouTube",
      "type": "Video",
      "thumbnail": "https://...",
      "rating": 4.5,
      "duration": 2.5,
      "score": 0.95,
      "reason": "Matches your Python Beginner preference"
    }
  ]
}
```

---

## Resource Endpoints

### 1. Track Resource View
**Endpoint:** `POST /api/resource/<id>/track`

**Request:**
```json
{
  "time_spent": 30,
  "completion_percentage": 50
}
```

**Response:**
```json
{
  "success": true,
  "message": "Resource tracked successfully"
}
```

---

### 2. Rate Resource
**Endpoint:** `POST /api/resource/<id>/rate`

**Request:**
```json
{
  "rating": 5,
  "review": "Excellent tutorial!"
}
```

**Response:**
```json
{
  "success": true,
  "message": "Resource rated successfully"
}
```

**Validation:**
- Rating: 1-5 (integer)
- Review: Optional, max 500 characters

---

### 3. Save Resource
**Endpoint:** `POST /api/resource/<id>/save`

**Request:**
```json
{
  "collection": "Python Learning"
}
```

**Response:**
```json
{
  "success": true,
  "message": "Resource saved successfully"
}
```

---

### 4. Unsave Resource
**Endpoint:** `POST /api/resource/<id>/unsave`

**Response:**
```json
{
  "success": true,
  "message": "Resource removed from saved"
}
```

---

### 5. Get Resource Details
**Endpoint:** `GET /api/resource/<id>`

**Response:**
```json
{
  "success": true,
  "resource": {
    "id": 1,
    "resource_type": "Video",
    "title": "Python Basics",
    "description": "Learn Python fundamentals...",
    "url": "https://youtube.com/...",
    "platform": "YouTube",
    "skill_level": "Beginner",
    "budget_type": "Free",
    "learning_domain": "Python",
    "rating": 4.5,
    "duration_hours": 2.5,
    "thumbnail_url": "https://...",
    "source_platform": "YouTube"
  },
  "is_saved": false,
  "watch_history": {
    "time_spent_minutes": 30,
    "completion_percentage": 50,
    "rating": 5,
    "is_completed": false
  }
}
```

---

## Search Endpoints

### 1. Search Resources
**Endpoint:** `GET /api/search?q=python&type=Video&level=Beginner&budget=Free&limit=10`

**Parameters:**
- `q` (required): Search query
- `type` (optional): Video|Course|GitHub|Documentation|Practice
- `level` (optional): Beginner|Intermediate|Pro
- `budget` (optional): Free|Budget-Friendly|Premium
- `limit` (optional): Max results (default: 10)

**Response:**
```json
{
  "success": true,
  "results": [
    {
      "id": 1,
      "resource_type": "Video",
      "title": "Python Basics Tutorial",
      "description": "Learn Python fundamentals...",
      "url": "https://youtube.com/...",
      "platform": "YouTube",
      "skill_level": "Beginner",
      "budget_type": "Free",
      "rating": 4.5,
      "duration_hours": 2.5
    }
  ],
  "count": 1
}
```

---

## Feedback Endpoints

### 1. Submit Feedback
**Endpoint:** `POST /api/feedback`

**Request:**
```json
{
  "recommendation_id": 1,
  "resource_id": 5,
  "feedback_type": "Relevant",
  "feedback_text": "Great recommendation!"
}
```

**Feedback Types:**
- Relevant
- Not Relevant
- Quality
- Outdated
- Other

**Response:**
```json
{
  "success": true,
  "message": "Feedback submitted successfully"
}
```

---

## User Endpoints

### 1. Get User Preferences
**Endpoint:** `GET /api/user/preferences`

**Response:**
```json
{
  "success": true,
  "preferences": {
    "id": 1,
    "user_id": 1,
    "learning_domain": "Python",
    "skill_level": "Beginner",
    "budget_category": "Free",
    "learning_style": "Video Tutorials",
    "preferred_languages": ["English"]
  }
}
```

---

### 2. Update User Preferences
**Endpoint:** `POST /api/user/preferences`

**Request:**
```json
{
  "learning_domain": "Python",
  "skill_level": "Intermediate",
  "budget_category": "Budget-Friendly",
  "learning_style": "Project-Based"
}
```

**Response:**
```json
{
  "success": true,
  "message": "Preferences updated successfully",
  "preferences": {}
}
```

---

### 3. Get User Profile
**Endpoint:** `GET /api/user/profile`

**Response:**
```json
{
  "success": true,
  "user": {
    "id": 1,
    "username": "johndoe",
    "email": "john@example.com",
    "first_name": "John",
    "last_name": "Doe",
    "profile_picture": "https://...",
    "created_at": "2024-01-15T10:30:00"
  }
}
```

---

### 4. Get User Statistics
**Endpoint:** `GET /api/user/stats`

**Response:**
```json
{
  "success": true,
  "stats": {
    "total_watched": 15,
    "total_saved": 8,
    "completed_resources": 5,
    "total_skills": 3,
    "total_hours": 45,
    "skills": [
      {
        "id": 1,
        "user_id": 1,
        "skill_name": "Python",
        "proficiency_level": "Intermediate",
        "hours_learned": 35,
        "resources_completed": 4
      }
    ]
  }
}
```

---

## Error Codes

| Code | Status | Message |
|------|--------|---------|
| 200 | OK | Request successful |
| 400 | Bad Request | Invalid request parameters |
| 401 | Unauthorized | Authentication required |
| 403 | Forbidden | Access denied |
| 404 | Not Found | Resource not found |
| 500 | Server Error | Internal server error |

---

## Rate Limiting

The API implements rate limiting:
- **Default:** 100 requests per hour per user
- **Burst:** Up to 10 requests per second

---

## Code Examples

### Python (requests)
```python
import requests

# Login
response = requests.post('http://localhost:5000/auth/login', json={
    'username': 'johndoe',
    'password': 'password123'
})
print(response.json())

# Get recommendations
response = requests.get('http://localhost:5000/api/recommendations?limit=5')
print(response.json())

# Search resources
response = requests.get('http://localhost:5000/api/search?q=python&level=Beginner')
print(response.json())
```

### JavaScript (fetch)
```javascript
// Login
fetch('/auth/login', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    username: 'johndoe',
    password: 'password123'
  })
})
.then(res => res.json())
.then(data => console.log(data));

// Get recommendations
fetch('/api/recommendations?limit=5')
  .then(res => res.json())
  .then(data => console.log(data));

// Save resource
fetch('/api/resource/1/save', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({ collection: null })
})
.then(res => res.json())
.then(data => console.log(data));
```

### cURL
```bash
# Login
curl -X POST http://localhost:5000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"johndoe","password":"password123"}'

# Get recommendations
curl http://localhost:5000/api/recommendations?limit=5

# Search resources
curl "http://localhost:5000/api/search?q=python&level=Beginner"

# Save resource
curl -X POST http://localhost:5000/api/resource/1/save \
  -H "Content-Type: application/json" \
  -d '{"collection":null}'
```

---

## Webhook Support (Future)

Planned webhook events:
- `user.registered` - New user registration
- `recommendation.viewed` - Recommendation clicked
- `resource.completed` - Resource marked complete
- `skill.advanced` - User advances skill level

---

## Deprecation Policy

API endpoints deprecated with 6-month notice.
Version 2.0 planned for Q4 2024.

---

**Last Updated:** 2024
**Version:** 1.0.0
