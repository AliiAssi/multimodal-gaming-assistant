import logging

logger = logging.getLogger(__name__)

async def cleanup_session(session):
    """Cleans up the session resources.
    
    Args:
        session: ClientSession instance to clean up
    """
    session.active = False
    
    # Cancel send task if it exists
    if session.send_task:
        try:
            logger.info(f"Canceling send task for client {session.sid}")
            session.send_task.cancel()
        except Exception as e:
            logger.error(f"Error canceling send task: {e}")
    
    # Cancel receive task if it exists
    if session.receive_task:
        try: 
            logger.info(f"Canceling receive task for client {session.sid}")
            session.receive_task.cancel()
        except Exception as e:
            logger.error(f"Error canceling receive task: {e}")
    
    # Cancel analysis task if it exists
    if hasattr(session.analyzer, 'analysis_task') and session.analyzer.analysis_task:
        try:
            logger.info(f"Canceling analysis task for client {session.sid}")
            session.analyzer.analysis_task.cancel()
        except Exception as e:
            logger.error(f"Error canceling analysis task: {e}")
            
    # Ensure we clear the reference to the tasks
    session.send_task = None
    session.receive_task = None
    if hasattr(session.analyzer, 'analysis_task'):
        session.analyzer.analysis_task = None
            
    logger.info(f"Cleanup completed for client {session.sid}")