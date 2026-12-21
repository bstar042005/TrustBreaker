
from flask import Blueprint, jsonify

health_bp = Blueprint("health", __name__)

@health_bp.route("/", methods=["GET"])
def home():
    return jsonify({
        "message": "TrustBreaker AI Backend is running!",
        "status": "success"
    })

@health_bp.route("/api/health", methods=["GET"])
def health():
    return jsonify({
        "status": "healthy"
    })
