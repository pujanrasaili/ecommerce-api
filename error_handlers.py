from flask import jsonify
from werkzeug.exceptions import HTTPException


def register_error_handlers(app):

    @app.errorhandler(HTTPException)
    def handle_http_error(error):
        response = error.get_response()

        response.data = app.json.dumps({
            "message": error.description,
            "error": error.name,
            "status": error.code
        })

        response.content_type = "application/json"

        return response

    @app.errorhandler(500)
    def handle_internal_error(error):
        return jsonify({
            "message": "An unexpected server error occurred",
            "error": "Internal Server Error",
            "status": 500
        }), 500
