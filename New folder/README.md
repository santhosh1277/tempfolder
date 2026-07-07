# StepBeyond API Documentation

## API Request Flow Diagram

This document outlines how API requests are processed through the StepBeyond application, showing the path each request takes from entry point to the database.

---

## Application Entry Point

```
run.py (main execution)
  ↓
  └─→ app.create_app() [app/__init__.py]
        ├─→ Flask App Initialization
        ├─→ CORS Configuration
        ├─→ Database Initialization: init_db() [app/models.py]
        │    └─→ Neo4j Driver Setup
        ├─→ Blueprint Registration
        │    ├─→ auth_bp [app/auth.py] at /api
        │    └─→ courses_bp [app/courses.py] at /api
        └─→ Root Route: GET / → returns status message
```

---

## Authentication Endpoints

### 1. User Signup
```
POST /api/signup (request)
  ↓
  └─→ auth.py → signup()
        ├─→ Validate request data
        ├─→ Check if email already exists
        │    └─→ models.py → find_user_by_email(email)
        │         └─→ Neo4j Query: MATCH (u:User {email: $email})
        ├─→ Hash password (werkzeug.security.generate_password_hash)
        ├─→ models.py → create_user()
        │    └─→ Neo4j Query: CREATE (u:User {...}) RETURN u
        └─→ Response: 201 Created
```

### 2. User Login
```
POST /api/login (request)
  ↓
  └─→ auth.py → login()
        ├─→ Validate request data
        ├─→ models.py → find_user_by_email(email)
        │    └─→ Neo4j Query: MATCH (u:User {email: $email}) RETURN u
        ├─→ Verify password (werkzeug.security.check_password_hash)
        ├─→ Generate JWT Token: jwt.encode()
        │    └─→ auth.py → generate_token(email, firstname)
        └─→ Response: 200 OK with token and user data
```

### 3. Get User Profile (Protected)
```
GET /api/profile (request)
  ↓
  └─→ auth.py → profile() [with @token_required decorator]
        ├─→ @token_required validation
        │    └─→ Extract and decode JWT token from Authorization header
        ├─→ Extract user email from token
        ├─→ models.py → find_user_by_email(email)
        │    └─→ Neo4j Query: MATCH (u:User {email: $email}) RETURN u
        └─→ Response: 200 OK with user profile
```

### 4. Verify Token (Protected)
```
GET /api/verify (request)
  ↓
  └─→ auth.py → verify() [with @token_required decorator]
        ├─→ @token_required validation
        │    └─→ Extract and decode JWT token from Authorization header
        ├─→ Verify token expiration and validity
        └─→ Response: 200 OK with valid, email, firstname
```

---

## Courses Endpoints

### 5. Get All Courses (No Authentication Required)
```
GET /api/courses?limit={limit}&skip={skip} (request)
  ↓
  └─→ courses.py → get_courses()
        ├─→ Extract query parameters: limit, skip
        ├─→ models.py → get_all_courses(limit, skip)
        │    └─→ Neo4j Query: MATCH (c:Course) RETURN c [SKIP {skip}] [LIMIT {limit}]
        └─→ Response: 200 OK with courses list and count
```

### 6. Get Course by ID (No Authentication Required)
```
GET /api/courses/{course_id} (request)
  ↓
  └─→ courses.py → get_course(course_id)
        ├─→ Extract path parameter: course_id
        ├─→ models.py → find_course_by_id(course_id)
        │    └─→ Neo4j Query: MATCH (c:Course {courseId: $courseId}) RETURN c LIMIT 1
        └─→ Response: 200 OK with course data or 404 Not Found
```

### 7. Get Course by Code (No Authentication Required)
```
GET /api/courses/code/{code} (request)
  ↓
  └─→ courses.py → get_course_by_code(code)
        ├─→ Extract path parameter: code
        ├─→ models.py → find_course_by_code(code)
        │    └─→ Neo4j Query: MATCH (c:Course {code: $code}) RETURN c LIMIT 1
        └─→ Response: 200 OK with course data or 404 Not Found
```

### 8. Search Courses (No Authentication Required)
```
GET /api/courses/search?q={query}&limit={limit} (request)
  ↓
  └─→ courses.py → search_courses_endpoint()
        ├─→ Extract query parameters: q (search text), limit
        ├─→ Validate search query is not empty
        ├─→ models.py → search_courses(query_text, limit)
        │    └─→ Neo4j Query: MATCH (c:Course) WHERE c.courseTitle CONTAINS $searchText OR c.code CONTAINS $searchText RETURN c LIMIT $limit
        └─→ Response: 200 OK with matching courses, count, query
```

### 9. Create New Course (Protected)
```
POST /api/courses (request with JSON body)
  ↓
  └─→ courses.py → add_course() [with @token_required decorator]
        ├─→ @token_required validation
        │    └─→ Extract and decode JWT token from Authorization header
        ├─→ Validate request JSON data
        ├─→ Validate required fields: courseId, courseTitle, code
        ├─→ models.py → create_course(data)
        │    └─→ Neo4j Query: CREATE (c:Course {...}) RETURN c
        └─→ Response: 201 Created with courseId or error messages
```

---

## Database Layer

### Neo4j Connection Flow
```
models.py
  ├─→ init_db(app)
  │    └─→ GraphDatabase.driver(uri, auth=(user, password))
  │         └─→ Store driver in app.extensions['neo4j_driver']
  ├─→ get_driver()
  │    └─→ Retrieve driver from current_app.extensions['neo4j_driver']
  └─→ Session Management
       ├─→ driver.session(database=db) [use custom database if available]
       └─→ Fallback: driver.session() [default database]
```

---

## File Structure and Components

```
StepBeyond/
├── run.py                    # Entry point - initializes Flask app
├── setup_database.py         # Database setup script
├── load_courses.py           # Courses data loader
├── app/
│   ├── __init__.py          # App factory function: create_app()
│   ├── config.py            # Configuration settings
│   ├── auth.py              # Authentication routes and JWT logic
│   │   ├── signup()         → POST /api/signup
│   │   ├── login()          → POST /api/login
│   │   ├── profile()        → GET /api/profile
│   │   ├── verify()         → GET /api/verify
│   │   ├── generate_token() (helper)
│   │   └── token_required() (decorator)
│   ├── courses.py           # Courses routes
│   │   ├── get_courses()           → GET /api/courses
│   │   ├── get_course()            → GET /api/courses/{course_id}
│   │   ├── get_course_by_code()    → GET /api/courses/code/{code}
│   │   ├── search_courses_endpoint() → GET /api/courses/search
│   │   └── add_course()            → POST /api/courses
│   └── models.py            # Database operations (Neo4j)
│       ├── init_db()
│       ├── get_driver()
│       ├── create_user()
│       ├── find_user_by_email()
│       ├── create_course()
│       ├── bulk_create_courses()
│       ├── get_all_courses()
│       ├── find_course_by_id()
│       ├── find_course_by_code()
│       └── search_courses()
├── requirements.txt          # Project dependencies
└── tests/                    # Test files
    ├── test_courses_api.py
    ├── test_neo4j.py
    └── test_passwords.py
```

---

## Summary of Endpoints

| Method | Endpoint | Protected | Flow |
|--------|----------|-----------|------|
| POST | `/api/signup` | ❌ No | signup() → find_user_by_email() → create_user() |
| POST | `/api/login` | ❌ No | login() → find_user_by_email() → generate_token() |
| POST | `/api/logout` | ✅ Yes | logout() → token_required → revoke redis session |
| GET | `/api/profile` | ✅ Yes | profile() → token_required → find_user_by_email() |
| GET | `/api/verify` | ✅ Yes | verify() → token_required |
| GET | `/api/courses` | ❌ No | get_courses() → get_all_courses() |
| GET | `/api/courses/{id}` | ❌ No | get_course() → find_course_by_id() |
| GET | `/api/courses/code/{code}` | ❌ No | get_course_by_code() → find_course_by_code() |
| GET | `/api/courses/search` | ❌ No | search_courses_endpoint() → search_courses() |
| POST | `/api/courses` | ✅ Yes | add_course() → token_required → create_course() |

---

## Key Components Explanation

### Flask Blueprints
- **auth_bp**: Contains all authentication-related routes
- **courses_bp**: Contains all course-related routes
- Both registered under `/api` prefix

### Authentication Flow
1. User provides credentials (email + password)
2. Credentials verified against Neo4j database
3. JWT token generated with user email and firstname
4. Token sent to client and used in Authorization header for protected routes

### Database Operations
- All database calls use Neo4j driver with session management
- Fallback mechanism to default database if custom database fails
- Batch operations supported for bulk course creation

### Error Handling
- Each endpoint includes try-catch blocks
- Returns appropriate HTTP status codes (201, 200, 400, 401, 404, 409, 500)
- Consistent JSON error response format

---

## Configuration

Configuration is managed in `app/config.py` with the following key settings:
- `JWT_SECRET`: Secret key for JWT token encoding/decoding
- `JWT_EXPIRATION_HOURS`: Token expiration time
- `SESSION_CACHE_ENABLED`: Enable/disable Redis-backed JWT session management
- `SESSION_CACHE_FAIL_OPEN`: If true, allow auth to continue when Redis is temporarily unavailable
- `SESSION_CACHE_PREFIX`: Key prefix used for session records in Redis
- `REDIS_URL`: Optional full Redis connection URL (takes precedence if set)
- `REDIS_HOST`: Redis host when `REDIS_URL` is not provided
- `REDIS_PORT`: Redis port when `REDIS_URL` is not provided
- `REDIS_DB`: Redis DB index when `REDIS_URL` is not provided
- `REDIS_PASSWORD`: Redis password when `REDIS_URL` is not provided
- `NEO4J_URI`: Database connection URI
- `NEO4J_USER`: Database username
- `NEO4J_PASSWORD`: Database password
- `NEO4J_DATABASE`: Custom database name (optional)

