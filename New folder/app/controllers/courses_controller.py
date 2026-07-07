"""
Course management API endpoints
"""

from flask import Blueprint, jsonify, request

from .auth_controller import token_required
from ..services import course_service

courses_bp = Blueprint('courses', __name__)


@courses_bp.route('/courses', methods=['GET'])
def get_courses():
    """
    Get all courses with optional pagination
    Query params: limit (int), skip (int)
    """
    try:
        limit = request.args.get('limit', type=int)
        skip = request.args.get('skip', default=0, type=int)

        courses = course_service.list_courses(limit=limit, skip=skip)

        return jsonify({
            'success': True,
            'count': len(courses),
            'courses': courses
        }), 200
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@courses_bp.route('/courses/search', methods=['GET'])
def search_courses_endpoint():
    """
    Search courses by title or code
    Query params: q (string), limit (int, default=50)
    """
    try:
        query = request.args.get('q', '').strip()
        limit = request.args.get('limit', default=50, type=int)

        if not query:
            return jsonify({
                'success': False,
                'error': 'Search query is required'
            }), 400

        courses = course_service.search_courses_by_query(query, limit=limit)

        return jsonify({
            'success': True,
            'count': len(courses),
            'query': query,
            'courses': courses
        }), 200
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@courses_bp.route('/courses/recommendations', methods=['POST'])
def get_recommendations():
    """Get course recommendations from AI model based on user preferences"""
    try:
        data = request.get_json()

        if not data:
            return jsonify({
                'success': False,
                'error': 'No data provided'
            }), 400

        # Validate required fields
        required_fields = ['current_qqi', 'current_degree', 'interests', 'career_goal', 'experience']
        for field in required_fields:
            if field not in data:
                return jsonify({
                    'success': False,
                    'error': f'Missing required field: {field}'
                }), 400

        # Get recommendations from AI model
        ai_response = course_service.get_course_recommendations(data)

        # Return the AI response directly with success flag
        return jsonify({
            'success': True,
            **ai_response
        }), 200
    except Exception as e:
        print(f"Error in get_recommendations: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@courses_bp.route('/courses/recommendations/selected', methods=['POST'])
def save_selected_recommendation():
    """Save user-selected recommended course and link it with user email from jwtToken."""
    try:
        data = request.get_json()

        if not data:
            return jsonify({
                'success': False,
                'error': 'No data provided'
            }), 400

        required_fields = ['course_name', 'skills', 'career_outcomes', 'next_progression_level', 'jwtToken']
        for field in required_fields:
            if field not in data:
                return jsonify({
                    'success': False,
                    'error': f'Missing required field: {field}'
                }), 400

        result = course_service.save_selected_recommended_course(data)

        return jsonify({
            'success': True,
            'message': 'Selected recommended course saved successfully',
            'email': result['email'],
            'selection': result['selection']
        }), 201
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@courses_bp.route('/courses/recommendations/selected', methods=['GET'])
def get_saved_selected_recommendations():
    """Get saved selected recommended courses for user email extracted from jwtToken."""
    try:
        jwt_token = request.args.get('jwtToken', '').strip()

        if not jwt_token:
            return jsonify({
                'success': False,
                'error': 'jwtToken query parameter is required'
            }), 400

        result = course_service.get_selected_recommended_courses(jwt_token)

        return jsonify({
            'success': True,
            'email': result['email'],
            'count': len(result['selections']),
            'selections': result['selections']
        }), 200
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@courses_bp.route('/courses/<course_id>', methods=['GET'])
def get_course(course_id):
    """Get a specific course by ID"""
    try:
        course = course_service.get_course_by_id(course_id)

        if not course:
            return jsonify({
                'success': False,
                'error': 'Course not found'
            }), 404

        return jsonify({
            'success': True,
            'course': course
        }), 200
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@courses_bp.route('/courses', methods=['POST'])
@token_required
def add_course():
    """Add a new course (protected endpoint)"""
    try:
        data = request.get_json()

        if not data:
            return jsonify({
                'success': False,
                'error': 'No data provided'
            }), 400

        # Validate required fields
        required_fields = ['courseId', 'courseTitle', 'code']
        for field in required_fields:
            if field not in data:
                return jsonify({
                    'success': False,
                    'error': f'Missing required field: {field}'
                }), 400

        course_service.add_course(data)

        return jsonify({
            'success': True,
            'message': 'Course created successfully',
            'courseId': data['courseId']
        }), 201
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@courses_bp.route('/courses/qqi/<int:qqi_level>', methods=['GET'])
def get_courses_by_qqi(qqi_level):
    """Get courses by QQI level"""
    try:
        courses = course_service.get_courses_by_qqi(qqi_level)

        return jsonify({
            'success': True,
            'count': len(courses),
            'qqi_level': qqi_level,
            'courses': courses
        }), 200
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500
