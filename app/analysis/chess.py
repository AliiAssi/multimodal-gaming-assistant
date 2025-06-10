import asyncio
import base64
import time

from google.genai import types
from app.config import Config
from app.gemini.prompts import CHESS_ANALYSIS_PROMPT, CHESS_GREETING_PROMPT
from google import genai

class ChessAnalyzer:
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
        self.ANALYSIS_PROMPT = CHESS_ANALYSIS_PROMPT
        print(f"[{self.session.sid}] ChessAnalyzer initialized")
    
    
    async def extract_fen_from_image_via_gemini(self,session, base64_image: str):
        try:
            prompt = """
        You are a chess engine assistant. Given an image of a chessboard, extract the current position and return it in Forsyth–Edwards Notation (FEN). 
        Only return the FEN string. Assume it's White to move unless it's obviously Black.
        """

            image_bytes = base64.b64decode(base64_image)
            image_blob = types.Blob(data=image_bytes, mime_type="image/jpeg")

            # Send the text prompt first
            await session.gemini_session.send_realtime_input(text=prompt)

            # Then send the image
            fen_extracted = await session.gemini_session.send_realtime_input(media=image_blob)
            # print(f"[FEN Extraction] FEN extracted: {fen_extracted}")

            # The response should now arrive in receive_from_gemini()
            print("[FEN Extraction] Prompt + Image sent")
            return fen_extracted

        except Exception as e:
            print(f"Error sending image for FEN extraction: {e}")
            return "Error extracting FEN"


    async def send_periodic_analysis(self):
        """Analyze the screen content periodically."""        
        # Initialize last analysis time to current time
        await asyncio.sleep(0.1)  # Allow time for session to initialize

        self.last_analysis_time = time.time()
        
        while self.session.active:
            if not self.session.is_greeting_sent:
                print(f"[{self.session.sid}] Sending greeting prompt")
                await self.session.gemini_session.send_realtime_input(text=CHESS_GREETING_PROMPT)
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

                    # Step 1: Extract FEN from the image
                    fen_extracted = await self.extract_fen_from_image_via_gemini(self.session, self.last_screen_image)


                    await self.session.gemini_session.send_realtime_input(text=self.ANALYSIS_PROMPT + f"\nCurrent Board FEN: {fen_extracted}\n. Don't recite the FEN, just analyze the position and provide suggestions.")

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