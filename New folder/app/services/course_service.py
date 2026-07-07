import json
import os
import re
from datetime import date, datetime

import jwt
import requests
from flask import current_app
from . import auth_service

from ..repositories.course_repository import (
    create_course,
    find_course_by_id,
    get_all_courses,
    search_courses,
    get_course_by_level
)
from ..repositories.recommended_selection_repository import (
    save_user_selected_recommended_course,
    get_user_selected_recommended_courses_by_email,
)

# Cache for storing recommendations
_recommendations_cache = {}


def _to_json_safe(value):
    """Recursively convert values to JSON-serializable primitives."""
    if value is None or isinstance(value, (str, int, float, bool)):
        return value

    if isinstance(value, (datetime, date)):
        return value.isoformat()

    if isinstance(value, dict):
        return {k: _to_json_safe(v) for k, v in value.items()}

    if isinstance(value, (list, tuple, set)):
        return [_to_json_safe(item) for item in value]

    # Handle Neo4j temporal values (e.g., neo4j.time.DateTime)
    if hasattr(value, 'iso_format') and callable(value.iso_format):
        try:
            return value.iso_format()
        except Exception:
            pass

    if hasattr(value, 'isoformat') and callable(value.isoformat):
        try:
            return value.isoformat()
        except Exception:
            pass

    return str(value)


def list_courses(limit=None, skip=0):
    return get_all_courses(limit=limit, skip=skip)


def get_course_by_id(course_id):
    return find_course_by_id(course_id)


def search_courses_by_query(query, limit=50):
    return search_courses(query, limit=limit)


def add_course(course_data):
    return create_course(course_data)


def _parse_course_recommendation(title, index):
    """Parse AI model response title and extract structured data"""
    
    # Extract course name (from the number prefix until " - " or ":")
    course_name_match = re.search(r'^\d+\.\s+([^:-]+)', title)
    course_name = course_name_match.group(1).strip() if course_name_match else "Master's Program"
    
    # Extract skills from multiple possible formats
    skills = []
    
    # Format 1: "Key Skills: skill1, skill2, skill3"
    skills_match = re.search(r'(?:Key|key)\s+Skills:\s*([^-|]*?)(?:\s*[-|]|$)', title)
    if skills_match:
        skills_text = skills_match.group(1).strip()
        # Split by comma and clean up
        skills = [s.strip() for s in skills_text.split(',') if s.strip()]
    
    # Format 2: "Skills Matches: skill1 & skill2 & skill3"
    if not skills:
        skills_match = re.search(r'Skills Matches:\s*([^,|]*(?:[&,][^,|]*)*)', title)
        if skills_match:
            skills_text = skills_match.group(1).strip()
            # Split by & or comma and clean up
            skills = [s.strip() for s in re.split(r'[&,]', skills_text) if s.strip()]
    
    # Remove "Skill" prefix if present
    skills = [s.replace('Skill', '').strip() for s in skills if s.strip()]
    
    # Extract careers from multiple possible formats
    careers = []
    
    # Format 1: "Career1: X, Careers2: Y"
    career_patterns = [
        r'Career1:\s*([^,]+)(?:,|$)',
        r'Careers2:\s*([^,]+)(?:,|$)',
        r'Careers:\s*([^,]+(?:,\s*[^|]*)*?)(?:\s*[-|]|$)',
    ]
    
    for pattern in career_patterns:
        matches = re.findall(pattern, title)
        for match in matches:
            # Split by comma and add each career
            career_list = [c.strip() for c in match.split(',')]
            careers.extend(career_list)
    
    # Format 2: "Graduates to careers/roles such as X, Y, Z"
    grad_match = re.search(r'(?:Graduates to|to)\s+(?:careers|roles)\s+such as\s+([^|]*?)(?:\s*[-|]|$)', title)
    if grad_match:
        career_text = grad_match.group(1).strip()
        career_list = [c.strip() for c in career_text.split(',') if c.strip()]
        careers.extend(career_list)
    
    # Remove duplicates and clean up
    careers = list(dict.fromkeys([c for c in careers if c and len(c) > 2]))
    
    # Extract next steps (if mentioned)
    next_steps = []
    next_match = re.search(r'Next[:\s]+(?:step[s]?\s+)?(?:Careers such as|careers such as)\s+([^"]+?)(?:\s*$|")', title)
    if next_match:
        next_text = next_match.group(1).strip()
        next_steps = [s.strip() for s in next_text.split(',') if s.strip()]
    
    return {
        'id': index + 1,
        'title': f"{index + 1}. {course_name}",
        'courseName': course_name,
        'skills': skills,
        'careers': careers,
        'nextSteps': next_steps,
        'isRecommended': index == 0
    }


def map_recommendations_response(ai_response):
    """Map AI model response to frontend expected format"""
    def _as_list(value):
        """Normalize API values into a list for stable frontend contracts."""
        if value is None:
            return []
        if isinstance(value, list):
            return [item for item in value if item not in (None, "")]
        if isinstance(value, str):
            return [value] if value.strip() else []
        return [value]

    # Defensive: handle if ai_response is a string (not a dict)
    if isinstance(ai_response, str):
        try:
            ai_response = json.loads(ai_response)
        except Exception:
            print("AI response is not JSON, returning empty recommendations.")
            return {'recommendations': []}

    recommendations = ai_response.get('recommendations', [])

    # Log the raw response to see the format
    print("=" * 80)
    print("RAW AI RESPONSE:")
    print(json.dumps(recommendations, indent=2))
    print("=" * 80)

    # New logic: take only available fields, leave others blank/empty
    mapped_recommendations = []
    for rec in recommendations:
        career_outcomes = rec.get('career_outcomes')
        if career_outcomes in (None, [], ''):
            career_outcomes = rec.get('careers', [])

        next_progression_level = rec.get('next_progression_level')
        if next_progression_level in (None, '', []):
            next_progression_level = rec.get('next_steps', [])

        mapped_recommendations.append({
            'title': rec.get('title', ''),
            'course_name': rec.get('course_name', ''),
            'skills': _as_list(rec.get('skills', [])),
            'career_outcomes': _as_list(career_outcomes),
            'next_progression_level': next_progression_level
        })

    print("=" * 80)
    print("PARSED RECOMMENDATIONS:")
    print(json.dumps(mapped_recommendations, indent=2))
    print("=" * 80)

    return {
        'recommendations': mapped_recommendations
    }


def get_course_recommendations(user_preferences):
    """
    Send user preferences to AI model and get course recommendations
    Uses caching to avoid redundant AI model calls
    """
    # Create a cache key from the user preferences
    cache_key = json.dumps(user_preferences, sort_keys=True)
    
    # Check if we have cached results for this exact request
    if cache_key in _recommendations_cache:
        print("Returning cached recommendations")
        return _recommendations_cache[cache_key]
    
    ai_model_url = "http://localhost:5002/generatellama"
    
    try:
        timeout_seconds = int(os.getenv("AI_MODEL_TIMEOUT", "800"))
        
        print(f"Sending request to AI model: {ai_model_url}")
        print(f"Payload: {user_preferences}")
        
        response = requests.post(ai_model_url, json=user_preferences, timeout=timeout_seconds)
        
        print(f"Response status code: {response.status_code}")
        print(f"Response text: {response.text[:500]}")  # First 500 chars
        
        response.raise_for_status()
        
        ai_response = response.json()
        
        # Map the response to frontend format
        result = map_recommendations_response(ai_response)
        
        # Cache the result
        _recommendations_cache.clear()  # Clear old cache
        _recommendations_cache[cache_key] = result
        
        print("Successfully cached recommendations")
        return result
    except requests.exceptions.ConnectionError as e:
        print(f"Connection error: {str(e)}")
        raise Exception(f"Cannot connect to AI model at {ai_model_url}. Make sure it's running.")
    except requests.exceptions.Timeout as e:
        print(f"Timeout error: {str(e)}")
        raise Exception("AI model request timed out. Try again.")
    except requests.exceptions.RequestException as e:
        print(f"Request error: {str(e)}")
        raise Exception(f"Failed to get recommendations from AI model: {str(e)}")
    except Exception as e:
        print(f"Unexpected error: {str(e)}")
        raise Exception(f"Error processing AI response: {str(e)}")

def get_courses_by_qqi(qqi_level):
    """Get courses by QQI level"""
    course_names = get_course_by_level(qqi_level)
    if not course_names:        raise Exception(f"No courses found for QQI level {qqi_level}")
    return course_names


def _as_list(value):
    """Normalize API values into a list for stable storage/response contracts."""
    if value is None:
        return []
    if isinstance(value, list):
        return [item for item in value if item not in (None, "")]
    if isinstance(value, str):
        return [value] if value.strip() else []
    return [value]


def _extract_email_from_jwt_token(jwt_token):
    """Decode JWT token and return user email claim."""
    token_value = jwt_token.strip()
    if token_value.startswith('Bearer '):
        token_value = token_value[7:].strip()

    try:
        # Keep jwtToken body/query flows backward-compatible with legacy tokens.
        payload = auth_service.decode_local_token(token_value, require_active_session=False)
    except jwt.ExpiredSignatureError as e:
        raise Exception("jwtToken has expired") from e
    except jwt.InvalidTokenError as e:
        raise Exception("Invalid jwtToken") from e

    email = payload.get('email')
    if not isinstance(email, str) or not email.strip():
        raise Exception("jwtToken does not contain email claim")

    return email.strip().lower()


def save_selected_recommended_course(payload):
    """Save selected recommended course and link it with the authenticated user email."""
    jwt_token = payload.get('jwtToken', '')
    if not isinstance(jwt_token, str) or not jwt_token.strip():
        raise Exception("jwtToken is required")

    email = _extract_email_from_jwt_token(jwt_token.strip())

    selected_course = {
        'course_name': payload.get('course_name', ''),
        'title': payload.get('title', ''),
        'skills': _as_list(payload.get('skills', [])),
        'career_outcomes': _as_list(payload.get('career_outcomes', [])),
        'next_progression_level': payload.get('next_progression_level', '')
    }

    if not isinstance(selected_course['course_name'], str) or not selected_course['course_name'].strip():
        raise Exception("course_name is required")

    selected_course['course_name'] = selected_course['course_name'].strip()
    if isinstance(selected_course['title'], str):
        selected_course['title'] = selected_course['title'].strip()

    result = save_user_selected_recommended_course(email, selected_course)
    if not result:
        raise Exception("Failed to save selected recommended course")

    return _to_json_safe(result)


def get_selected_recommended_courses(jwt_token):
    """Get saved selected recommended courses for the user represented by jwtToken."""
    if not isinstance(jwt_token, str) or not jwt_token.strip():
        raise Exception("jwtToken is required")

    email = _extract_email_from_jwt_token(jwt_token.strip())
    selections = get_user_selected_recommended_courses_by_email(email)

    return _to_json_safe({
        'email': email,
        'selections': selections
    })



