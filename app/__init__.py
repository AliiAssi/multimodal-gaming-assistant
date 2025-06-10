from flask import Flask
from flask_socketio import SocketIO

# Create SocketIO instance outside of create_app to avoid circular imports
socketio = SocketIO(cors_allowed_origins="*")

def create_app(config_object=None):
    """Application factory function."""
    app = Flask(__name__)
    
    # Default configuration
    app.config['SECRET_KEY'] = 'gemini-live-demo-secret-key'
    
    # Apply configuration object if provided
    if config_object:
        app.config.from_object(config_object)
    
    # Initialize extensions
    socketio.init_app(app)
    
    # Register blueprints
    from app.routes.main import main_bp
    app.register_blueprint(main_bp)
    
    # Initialize socket events
    from app.socket import events
    
    return app