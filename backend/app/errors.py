"""
Application Error Handlers

Registers global error handlers for the Flask application.
"""
import logging
import traceback

from flask import jsonify, request
from werkzeug.exceptions import HTTPException


def register_errorHandlers(app):
    """Register global error handlers for the Flask application."""
    
    @app.errorhandler(404)
    def not_found(error):
        return jsonify({
            "code": 404,
            "name": "NotFound",
            "message": "Resource not found",
            "details": None,
        }), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        db.session.rollback()
        return jsonify({
            "code": 500,
            "name": "InternalServerError",
            "message": "An unexpected error occurred",
            "details": traceback.format_exc() if app.debug else None,
        }), 500
    
    @app.errorhandler(Exception)
    def handle_exception(error):
        from werkzeug.exceptions import HTTPException
        if isinstance(error, HTTPException):
            return jsonify({
                "code": error.code,
                "name": error.name,
                "description": error.description,
                "details": None,
            }), error.code
        return jsonify({
            "code": 500,
            "name": "InternalServerError",
            "message": "An unexpected error occurred",
            "details": None,
        }), 500