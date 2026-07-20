from flask import Flask
from flask_cors import CORS
from pymongo import MongoClient
import os
from config import config

mongo_client = None
db = None

def create_app(config_name='development'):
    """Application factory."""
    global mongo_client, db
    
    app = Flask(__name__)
    CORS(app)
    
    # Load configuration
    app.config.from_object(config[config_name])
    
    # Initialize MongoDB
    mongo_client = MongoClient(app.config['MONGO_URI'])
    db = mongo_client.get_database()
    
    # Store db reference in app
    app.mongo_db = db
    
    # Register blueprints
    from app.routes import auth_routes, vehicle_routes, route_routes, check_routes
    
    app.register_blueprint(auth_routes.bp)
    app.register_blueprint(vehicle_routes.bp)
    app.register_blueprint(route_routes.bp)
    app.register_blueprint(check_routes.bp)
    
    # Create indexes
    _create_indexes(db)
    
    return app

def _create_indexes(db):
    """Create database indexes."""
    db.users.create_index('email', unique=True)
    db.vehicles.create_index('plate_number', unique=True)
    db.check_results.create_index('timestamp')
    db.safe_routes.create_index('route_name')

def get_db():
    """Get database instance."""
    return db
