from flask import Flask
import os
from .database import init_db

def create_app():
    app = Flask(__name__)
    
    # Ensure uploads folder exists
    UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.dirname(__file__)), "uploads")
    os.makedirs(UPLOAD_FOLDER, exist_ok=True)
    
    init_db()

    from .routes import main_bp
    app.register_blueprint(main_bp)

    return app
