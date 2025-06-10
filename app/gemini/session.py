import asyncio
import time
from queue import Queue
from app.config import Config
from app.gemini.client import client, get_live_connect_config
from app import socketio
from app.analysis.chess import ChessAnalyzer
from app.gemini.session_cleanup import cleanup_session
from app.gemini.stream_tasks import send_to_gemini, receive_from_gemini
from app.gemini.available_analyzers import AVAILABLE_ANALYZERS
import logging

logger = logging.getLogger(__name__)


class ClientSession:
    """Manages a client's session with the Gemini API."""
    
    def __init__(self, sid: str):
        """Initialize a new client session.
        
        Args:
            sid: Socket.IO session ID
        """
        self.sid = sid
        self.message_queue = Queue()
        self.gemini_session = None
        self.active = True
        self.send_task = None
        self.receive_task = None
        self.event_loop = None
        self.main_task = None  # Track the main session task
        self.last_interaction_time = time.time()
        self.is_greeting_sent = False
        self.voice_name_index = 0  # Default to voice index 0
        self.analyzer_index = 0  # Default to analyzer index 0

        self.analyzer = ChessAnalyzer(self)  # Default to ChessAnalyzer
    
    async def start_gemini_session(self):
        """Starts a new Gemini API session with the given configuration."""
        try:
            # Use async with to properly handle the context manager
            async with client.aio.live.connect(
                model=Config.MODEL, 
                config=get_live_connect_config(voice_name_index=self.voice_name_index), 
            ) as session:
                self.gemini_session = session
                logger.info(f"Connected to Gemini API for client {self.sid} with voice index {self.voice_name_index}")
                
                # Reset greeting sent flag when starting new session
                self.is_greeting_sent = False
                
                # Create task group for better coordination
                task_group = None
                
                try:
                    async with asyncio.TaskGroup() as tg:
                        task_group = tg
                        # Start all tasks - now using imported task functions
                        self.send_task = tg.create_task(send_to_gemini(self))
                        self.receive_task = tg.create_task(receive_from_gemini(self))
                        self.analyzer.analysis_task = tg.create_task(self.analyzer.send_periodic_analysis())
                        
                        # Block until one of the tasks exits or is cancelled
                        await asyncio.Future()
                except asyncio.CancelledError:
                    logger.info(f"Task group cancelled for client {self.sid}")
                    # We don't need to manually cancel tasks here as TaskGroup handles it
                finally:
                    if task_group is None:  
                        # Cancel tasks manually
                        for task in [self.send_task, self.receive_task]:
                            if task and not task.done():
                                task.cancel()
                        if hasattr(self.analyzer, 'analysis_task') and self.analyzer.analysis_task and not self.analyzer.analysis_task.done():
                            self.analyzer.analysis_task.cancel()
                    
        except asyncio.CancelledError:
            logger.info(f"Session cancelled for client {self.sid}")
        except Exception as e:
            logger.error(f"Error in Gemini session: {e}")
        finally:
            # Clean up the session
            await cleanup_session(self)
            logger.info(f"Gemini session closed for client {self.sid}")

    def add_message(self, message: str):
        """Adds a message to this client's queue for processing.
        
        Args:
            message: JSON message to send to Gemini
        """
        self.message_queue.put(message)
        self.last_interaction_time = time.time()
    
    def set_analyzer(self, analyzer_index):
        """Sets the analyzer for this client session.
        
        Args:
            analyzer_index: Index of the analyzer to use
        """
        try:
            # Convert to int if it's a string
            analyzer_index = int(analyzer_index)
            if analyzer_index < 0 or analyzer_index >= len(AVAILABLE_ANALYZERS):
                raise ValueError("Analyzer index out of range")
            
            # Check if analyzer class exists (not None)
            analyzer_class = AVAILABLE_ANALYZERS[analyzer_index]
            if analyzer_class is None:
                raise ValueError(f"Analyzer at index {analyzer_index} is not implemented")
            
            logger.info(f"Setting analyzer index to {analyzer_index} for client {self.sid}")
            self.analyzer_index = analyzer_index
            
            # If session is already active, we need to restart it with the new analyzer
            if self.gemini_session and self.active:
                logger.info(f"Analyzer change requires session restart for client {self.sid}")
                # Signal to client that analyzer is changing
                socketio.emit('status', {"status": "Changing analyzer..."}, room=self.sid)
                
                # Schedule session restart in the event loop
                if self.event_loop:
                    future = asyncio.run_coroutine_threadsafe(self._restart_session(), self.event_loop)
                    # Log any errors that occur during restart
                    future.add_done_callback(
                        lambda f: logger.error(f"Restart error: {f.exception()}") if f.exception() else 
                                 logger.info(f"Session restart completed for client {self.sid}")
                    )
            else:
                # If session is not active, just create the new analyzer immediately
                self._create_analyzer()
                
        except ValueError as e:
            logger.error(f"Invalid analyzer index: {e}")
    
    def _create_analyzer(self):
        """Create analyzer instance based on current analyzer_index."""
        try:
            analyzer_class = AVAILABLE_ANALYZERS[self.analyzer_index]
            if analyzer_class is None:
                logger.error(f"Analyzer at index {self.analyzer_index} is not implemented")
                # Fall back to default analyzer
                self.analyzer_index = 0
                analyzer_class = AVAILABLE_ANALYZERS[0]
            
            # Create new analyzer instance
            old_analyzer = self.analyzer
            self.analyzer = analyzer_class(self)
            
            # Transfer any relevant state from old analyzer if needed
            if hasattr(old_analyzer, 'last_screen_image'):
                self.analyzer.last_screen_image = old_analyzer.last_screen_image
            
            logger.info(f"Created new analyzer {analyzer_class.__name__} for client {self.sid}")
            
        except Exception as e:
            logger.error(f"Error creating analyzer: {e}")
            # Fall back to default analyzer
            self.analyzer_index = 0
            self.analyzer = ChessAnalyzer(self)
    
    def set_voice_name(self, voice_index):
        """Sets the voice name for this client session.
        
        Args:
            voice_index: Index of the voice to use
        """
        try:
            # Convert to int if it's a string
            voice_index = int(voice_index)
            logger.info(f"Setting voice name index to {voice_index} for client {self.sid}")
            self.voice_name_index = voice_index
            
            # If session is already active, we need to restart it with the new voice
            if self.gemini_session and self.active:
                logger.info(f"Voice change requires session restart for client {self.sid}")
                # Signal to client that voice is changing
                socketio.emit('status', {"status": "Changing voice..."}, room=self.sid)
                
                # Schedule session restart in the event loop
                if self.event_loop:
                    future = asyncio.run_coroutine_threadsafe(self._restart_session(), self.event_loop)
                    # Log any errors that occur during restart
                    future.add_done_callback(
                        lambda f: logger.error(f"Restart error: {f.exception()}") if f.exception() else 
                                 logger.info(f"Session restart completed for client {self.sid}")
                    )
        except ValueError:
            logger.error(f"Invalid voice index format: {voice_index}")
    
    async def _restart_session(self):
        """Restart the Gemini session with new voice/analyzer settings."""
        logger.info(f"Beginning restart sequence for client {self.sid}")
        
        # Save active state and explicitly mark as inactive during transition
        old_active = self.active
        self.active = False
        
        # Cancel the main task to force session termination
        if self.main_task and not self.main_task.done():
            logger.info(f"Cancelling main task for client {self.sid}")
            self.main_task.cancel()
            try:
                # Wait for cancellation to complete with timeout
                await asyncio.wait_for(asyncio.shield(self.main_task), timeout=1.0)
            except (asyncio.CancelledError, asyncio.TimeoutError):
                logger.info(f"Main task cancellation completed for client {self.sid}")
        
        # Force session cleanup to ensure all resources are properly released
        await cleanup_session(self)
        
        # Clear task references
        self.main_task = None
        self.send_task = None
        self.receive_task = None
        if hasattr(self.analyzer, 'analysis_task'):
            self.analyzer.analysis_task = None
        
        # Create new analyzer with current index BEFORE restarting session
        self._create_analyzer()
        
        # Wait a moment before restarting to ensure clean state
        await asyncio.sleep(1.0)
        
        # Only restart if it was active before
        if old_active:
            # Restore active state
            self.active = True
            logger.info(f"Creating new session task for client {self.sid}")
            
            # Start a new session task
            self.main_task = asyncio.create_task(self.start_gemini_session())
            logger.info(f"New session task created for client {self.sid}")
    
    async def cleanup(self):
        """Properly awaits the cleanup_session to ensure all tasks are canceled."""
        logger.info(f"Starting cleanup for client {self.sid}")
        self.active = False
        
        # Cancel the main task if it exists
        if self.main_task and not self.main_task.done():
            logger.info(f"Cancelling main task during cleanup for client {self.sid}")
            self.main_task.cancel()
            try:
                await asyncio.wait_for(self.main_task, timeout=1.0)
            except (asyncio.CancelledError, asyncio.TimeoutError):
                pass
        
        # Use the cleanup function to handle the rest
        await cleanup_session(self)
        logger.info(f"Cleanup completed for client {self.sid}")