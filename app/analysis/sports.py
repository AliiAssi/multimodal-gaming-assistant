import asyncio
import base64
import time

from google.genai import types
from app.config import Config
from app.gemini.prompts import SPORTS_GREETING_PROMPT, SPORTS_ANALYSIS_PROMPT
from google import genai

class SportsAnalyzer:
    """Handles chess board analysis functionality."""
    
    def __init__(self, session):
        """Initialize the analyzer with a reference to the parent session.
        
        Args:
            session: The parent ClientSession object
        """
        self.session = session  # Reference to parent session
        self.last_screen_image = None  # Store last frame
        self.last_analysis_time = 0
        self.is_processing_analysis = False
        self.analysis_task = None
        self.ANALYSIS_PROMPT = SPORTS_ANALYSIS_PROMPT
        print(f"[{self.session.sid}] SportsAnalyzer initialized")
    

    async def send_periodic_analysis(self):
        """Analyze the screen content periodically."""        
        # Initialize last analysis time to current time
        await asyncio.sleep(0.1)  # Allow time for session to initialize

        self.last_analysis_time = time.time()
        
        while self.session.active:
            if not self.session.is_greeting_sent:
                print(f"[{self.session.sid}] Sending greeting prompt")
                await self.session.gemini_session.send_realtime_input(text=SPORTS_GREETING_PROMPT)
                self.session.is_greeting_sent = True
                
            current_time = time.time()
            
            # Check if it's time for analysis and we have a frame
            if (current_time - self.last_analysis_time >= Config.SUGGESTION_INTERVAL and 
                self.last_screen_image is not None and 
                not self.is_processing_analysis):
                
                try:
                    self.is_processing_analysis = True
                    print(f"[{self.session.sid}] Analyzing frame")
                    
                    # Decode the image
                    img_data = base64.b64decode(self.last_screen_image)

                    await self.session.gemini_session.send_realtime_input(text=self.ANALYSIS_PROMPT)

                    blob = types.Blob(data=img_data, mime_type="image/jpeg")
                    await self.session.gemini_session.send_realtime_input(
                        media=blob
                    )

                    print(f"[Analysis] Request sent")
                    
                    # Update the last analysis time
                    self.last_analysis_time = current_time
                    
                except Exception as e:
                    print(f"Error during screen analysis: {e}")
                finally:
                    # Reset the processing flag
                    await asyncio.sleep(0.01)
                    self.is_processing_analysis = False
            
            # Sleep to reduce CPU usage
            await asyncio.sleep(0.01)