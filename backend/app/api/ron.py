"""
Ron Companion API Routes
Step-by-step implementation of the "Ron" concept.
"""

import traceback
from flask import request, jsonify
from . import ron_bp
from ..services.ron_service import RonService
from ..utils.logger import get_logger

logger = get_logger('mirofish.api.ron')

@ron_bp.route('/chat', methods=['POST'])
def ron_chat():
    """
    Chat with Ron.

    JSON Request:
    {
        "user_id": "user_123",
        "message": "Hello Ron!",
        "sentiment": {"score": 0.1} # Optional
    }
    """
    try:
        data = request.get_json() or {}
        user_id = data.get('user_id')
        message = data.get('message')
        sentiment = data.get('sentiment')

        if not user_id or not message:
            return jsonify({
                "success": False,
                "error": "Missing user_id or message"
            }), 400

        ron = RonService(user_id=user_id)
        result = ron.chat(message, sentiment)

        return jsonify({
            "success": True,
            "data": result
        })

    except Exception as e:
        logger.error(f"Ron chat failed: {str(e)}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@ron_bp.route('/memory', methods=['POST'])
def add_ron_memory():
    """
    Add a core memory to Ron.

    JSON Request:
    {
        "user_id": "user_123",
        "category": "dreams",
        "content": "I want to visit Mars one day."
    }
    """
    try:
        data = request.get_json() or {}
        user_id = data.get('user_id')
        category = data.get('category', 'daily')
        content = data.get('content')

        if not user_id or not content:
            return jsonify({
                "success": False,
                "error": "Missing user_id or content"
            }), 400

        ron = RonService(user_id=user_id)
        ron.add_core_memory(category, content)

        return jsonify({
            "success": True,
            "message": f"Memory added to category: {category}"
        })

    except Exception as e:
        logger.error(f"Failed to add Ron memory: {str(e)}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@ron_bp.route('/memory', methods=['GET'])
def get_ron_memories():
    """
    Get all core memories for a user.

    Query Params:
    ?user_id=user_123
    """
    try:
        user_id = request.args.get('user_id')

        if not user_id:
            return jsonify({
                "success": False,
                "error": "Missing user_id"
            }), 400

        ron = RonService(user_id=user_id)
        memories = ron.get_all_core_memories()

        return jsonify({
            "success": True,
            "data": {
                "user_id": user_id,
                "count": len(memories),
                "memories": memories
            }
        })

    except Exception as e:
        logger.error(f"Failed to get Ron memories: {str(e)}")
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500
