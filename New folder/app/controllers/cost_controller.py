from flask import Blueprint, jsonify, request
from ..services import cost_service

cost_bp = Blueprint('costs', __name__)

@cost_bp.route('/costs', methods=['GET'])
def get_costs():
    try:
        cost_of_counties = cost_service.get_cost_of_counties()
        return jsonify({
            'success': True,
            'cost_of_counties': cost_of_counties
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