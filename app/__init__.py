import logging
from flask import Flask, jsonify
from dotenv import load_dotenv
import os
from flask_cors import CORS

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def create_app():
    """Create and configure an instance of the Flask application."""
    app = Flask(__name__, 
                static_folder='../static', 
                template_folder='../templates')

    # Force production-like behavior to avoid HTML debugger pages
    app.config.update(
        ENV='production',
        DEBUG=False,
        TESTING=False,
        TRAP_HTTP_EXCEPTIONS=True
    )
    origins = os.getenv("CORS_ORIGINS", "*")
    CORS(app, resources={r"/*": {"origins": origins}})

    with app.app_context():
        # Register blueprints
        from . import routes
        app.register_blueprint(routes.bp)

    @app.errorhandler(404)
    def handle_404(e):
        return jsonify({"status": "error", "message": "غير موجود"}), 404

    @app.errorhandler(400)
    def handle_400(e):
        return jsonify({"status": "error", "message": "طلب غير صالح"}), 400

    @app.errorhandler(Exception)
    def handle_500(e):
        logger.exception("Unhandled error: %s", e)
        return jsonify({"status": "error", "message": "حدث خطأ داخلي"}), 500

    logger.info("Flask app created and configured.")
    return app
