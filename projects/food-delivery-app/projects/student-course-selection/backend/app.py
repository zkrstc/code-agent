from flask import Flask, jsonify, request
from flask_cors import CORS
from models import db
from routes import api_bp
import os

class Config:
    SQLALCHEMY_DATABASE_URI = 'sqlite:///courses.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SECRET_KEY = 'dev-secret-key'

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    
    CORS(app)
    db.init_app(app)
    
    with app.app_context():
        db.create_all()
    
    app.register_blueprint(api_bp, url_prefix='/api')
    
    @app.route('/api/health')
    def health():
        return jsonify({"status": "ok", "message": "Student Course Selection API"})

    return app

if __name__ == '__main__':
    app = create_app()
    # Explicitly using port 5000 to match script.js
    app.run(debug=True, port=5000)
