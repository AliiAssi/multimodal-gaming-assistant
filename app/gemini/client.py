import os
from google import genai
from google.genai import types
from app.config import Config
from app.gemini.gemini_config import speech_config, context_window_compression

# Set the API key from config
os.environ['GOOGLE_API_KEY'] = Config.GOOGLE_API_KEY

# Create the Gemini client
client = genai.Client(
    http_options={
        'api_version': 'v1alpha',
    }
)

# Configure Gemini session parameters
def get_live_connect_config(voice_name_index):
    """Returns the configuration for Gemini live connect."""
    return types.LiveConnectConfig(
        response_modalities=["AUDIO"],
        speech_config=speech_config(voice_name_index),
        context_window_compression=context_window_compression,
    )

