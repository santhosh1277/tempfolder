from flask import Blueprint, jsonify, request

from ..services import college_service

colleges_bp = Blueprint('colleges', __name__)


@colleges_bp.route('/colleges', methods=['GET'])
def get_colleges():
    """Get all colleges with optional pagination"""
    try:
        limit = request.args.get('limit', type=int)
        skip = request.args.get('skip', default=0, type=int)

        colleges = college_service.list_colleges(limit=limit, skip=skip)

        return jsonify({
            'success': True,
            'count': len(colleges),
            'colleges': colleges
        }), 200
    except ConnectionError:
        return jsonify({
            'success': False,
            'error': 'Database unavailable. Please try again shortly.'
        }), 503
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@colleges_bp.route('/colleges/<int:college_id>', methods=['GET'])
def get_college(college_id):
    """Get a college by ID"""
    try:
        college = college_service.get_college(college_id)

        if college is None:
            return jsonify({
                'success': False,
                'error': 'College not found'
            }), 404

        return jsonify({
            'success': True,
            'college': college
        }), 200
    except ConnectionError:
        return jsonify({
            'success': False,
            'error': 'Database unavailable. Please try again shortly.'
        }), 503
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500
