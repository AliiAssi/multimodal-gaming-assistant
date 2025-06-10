import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    """Base configuration."""
    SECRET_KEY = os.getenv('SECRET_KEY', 'game-assistant-live-demo-secret-key')
    GOOGLE_API_KEY = os.getenv('GOOGLE_API_KEY', 'your-key-here')
    MODEL = os.getenv('MODEL', 'gemini-2.0-flash-exp')
    SUGGESTION_INTERVAL = int(os.getenv('SUGGESTION_INTERVAL', 20))
    