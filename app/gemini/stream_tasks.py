import asyncio
import base64
import json
import time
from google.genai import types
from app import socketio
import logging

logger = logging.getLogger(__name__)

async def send_to_gemini(session):
    """Sends messages from the client queue to the Gemini API.
    
    Args:
        session: ClientSession instance that contains the message queue
    """
    try:
        while session.active:
            # Check if there are messages in the queue
            if not session.message_queue.empty():
                message = session.message_queue.get()
                try:
                    data = json.loads(message)
                    if "realtime_input" in data:
                        for chunk in data["realtime_input"]["media_chunks"]:
                            if chunk["mime_type"] == "audio/pcm":
                                await session.gemini_session.send_realtime_input(
                                    media=types.Blob(data=chunk["data"], mime_type="audio/pcm")
                                )
                            elif chunk["mime_type"] == "image/jpeg":
                                # Store just the last frame for analysis
                                session.analyzer.last_screen_image = chunk["data"]
                                
                                # Send to Gemini for normal processing
                                await session.gemini_session.send_realtime_input(
                                    media=types.Blob(data=chunk["data"], mime_type="image/jpeg")
                                )
                                session.last_interaction_time = time.time()
                except Exception as e:
                    logger.error(f"Error sending to Gemini: {e}")
            else:
                # Wait a bit to avoid busy-waiting
                await asyncio.sleep(0.01)
    except Exception as e:
        logger.error(f"Error in send_to_gemini: {e}")
    finally:
        logger.info(f"send_to_gemini closed for client {session.sid}")


async def receive_from_gemini(session):
    """Receives responses from the Gemini API and forwards them to the client.
    
    Args:
        session: ClientSession instance with an active Gemini session
    """
    try:
        while session.active and session.gemini_session:
            try:
                async for response in session.gemini_session.receive():
                    if not session.active:
                        break
                        
                    if response.server_content is None:
                        logger.warning(f'Unhandled server message! - {response}')
                        continue

                    model_turn = response.server_content.model_turn
                    if model_turn:
                        for part in model_turn.parts:
                            if hasattr(part, 'text') and part.text is not None:
                                socketio.emit('message', {"text": part.text}, room=session.sid)
                            elif hasattr(part, 'inline_data') and part.inline_data is not None:
                                base64_audio = base64.b64encode(part.inline_data.data).decode('utf-8')
                                socketio.emit('message', {"audio": base64_audio}, room=session.sid)
                        
                        # Reset the last interaction time when we receive a model response
                        session.last_interaction_time = time.time()

                    if response.server_content.turn_complete:
                        logger.info('\n<Turn complete>')
            except Exception as e:
                if "Session closed" in str(e):
                    break
                logger.error(f"Error receiving from Gemini: {e}")
                await asyncio.sleep(0.001)
    except Exception as e:
        logger.error(f"Error in receive_from_gemini outer loop: {e}")
    finally:
        logger.info(f"Gemini receive loop closed for client {session.sid}")