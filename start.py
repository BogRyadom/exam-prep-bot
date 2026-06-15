"""
Wrapper script to run both bot and API server.
Useful for Docker deployment where you need both services in one container.
"""

import asyncio
import logging
import os
import subprocess
import sys
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


async def run_bot():
    """Run the Telegram bot."""
    try:
        from main import main
        logger.info("Starting Telegram bot...")
        main()
    except Exception as e:
        logger.error(f"Bot error: {e}")
        raise


def run_api():
    """Run the FastAPI server in a subprocess."""
    try:
        logger.info("Starting FastAPI server...")
        import uvicorn
        port = int(os.getenv("PORT", 8000))
        uvicorn.run(
            "api.main:app",
            host="0.0.0.0",
            port=port,
            log_level="info"
        )
    except Exception as e:
        logger.error(f"API error: {e}")
        raise


def main():
    """Main entry point: run bot and API together."""
    logger.info("Exam Prep Bot - Starting services...")
    
    # Validate environment
    required_vars = [
        "TELEGRAM_BOT_TOKEN",
        "SUPABASE_URL",
        "SUPABASE_KEY"
    ]
    
    missing_vars = [var for var in required_vars if not os.getenv(var)]
    if missing_vars or not (os.getenv("ANTHROPIC_API_KEY") or os.getenv("GROQ_API_KEY")):
        missing = missing_vars[:]
        if not (os.getenv("ANTHROPIC_API_KEY") or os.getenv("GROQ_API_KEY")):
            missing.append("ANTHROPIC_API_KEY or GROQ_API_KEY")
        logger.error(f"Missing environment variables: {', '.join(missing)}")
        sys.exit(1)
    
    # Start API server in background thread
    import threading
    api_thread = threading.Thread(target=run_api, daemon=True)
    api_thread.start()
    logger.info("API server thread started")
    
    # Give API time to start
    import time
    time.sleep(2)
    
    # Run bot in main thread
    try:
        run_bot()
    except KeyboardInterrupt:
        logger.info("Shutdown requested")
        sys.exit(0)
    except Exception as e:
        logger.error(f"Fatal error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
