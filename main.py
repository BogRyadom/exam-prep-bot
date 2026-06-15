"""
Main entrypoint: initializes and runs the Telegram bot.
"""

import asyncio
import logging
import os
from dotenv import load_dotenv

from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    ConversationHandler,
    filters
)

from bot.handlers.onboarding import start_command, exam_selection_callback, CHOOSING_EXAM
from bot.handlers.quiz import quiz_command, quiz_answer_callback, QUIZ_IN_PROGRESS
from bot.handlers.current_affairs import (
    current_affairs_command, ca_answer_callback, CA_IN_PROGRESS
)
from bot.handlers.doubt import doubt_command, handle_photo_message
from bot.handlers.stats import stats_command

from core.ai_client import AIClient
from db.client import DatabaseClient

# Load environment variables
load_dotenv()

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def main() -> None:
    """
    Start the Telegram bot.
    """
    # Load configuration
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    supabase_url = os.getenv("SUPABASE_URL")
    supabase_key = os.getenv("SUPABASE_KEY")
    anthropic_api_key = os.getenv("ANTHROPIC_API_KEY")
    groq_api_key = os.getenv("GROQ_API_KEY")
    groq_model = os.getenv("GROQ_MODEL") or "llama-3.1-8b-instant"
    
    # Validate configuration
    if not all([token, supabase_url, supabase_key]) or not (anthropic_api_key or groq_api_key):
        logger.error("Missing required environment variables")
        raise ValueError(
            "Missing required environment variables: "
            "TELEGRAM_BOT_TOKEN, SUPABASE_URL, SUPABASE_KEY, and either ANTHROPIC_API_KEY or GROQ_API_KEY"
        )
    
    # Initialize clients
    db_client = DatabaseClient(supabase_url, supabase_key)
    ai_client = AIClient(
        api_key=anthropic_api_key,
        groq_api_key=groq_api_key,
        groq_model=groq_model
    )
    
    logger.info("Clients initialized successfully")
    
    # Create application
    app = Application.builder().token(token).build()
    
    # Store clients in bot_data for handlers
    app.bot_data["db_client"] = db_client
    app.bot_data["ai_client"] = ai_client
    
    # Onboarding conversation
    onboarding_handler = ConversationHandler(
        entry_points=[CommandHandler("start", start_command)],
        states={
            CHOOSING_EXAM: [
                CallbackQueryHandler(exam_selection_callback, pattern="^exam_")
            ]
        },
        fallbacks=[CommandHandler("start", start_command)]
    )
    
    # Quiz conversation
    quiz_handler = ConversationHandler(
        entry_points=[CommandHandler("quiz", quiz_command)],
        states={
            QUIZ_IN_PROGRESS: [
                CallbackQueryHandler(quiz_answer_callback, pattern="^answer_")
            ]
        },
        fallbacks=[CommandHandler("quiz", quiz_command)]
    )
    
    # Current affairs conversation
    ca_handler = ConversationHandler(
        entry_points=[CommandHandler("currentaffairs", current_affairs_command)],
        states={
            CA_IN_PROGRESS: [
                CallbackQueryHandler(ca_answer_callback, pattern="^ca_answer_")
            ]
        },
        fallbacks=[CommandHandler("currentaffairs", current_affairs_command)]
    )
    
    # Register handlers
    app.add_handler(onboarding_handler)
    app.add_handler(quiz_handler)
    app.add_handler(ca_handler)
    app.add_handler(CommandHandler("doubt", doubt_command))
    app.add_handler(CommandHandler("stats", stats_command))
    app.add_handler(MessageHandler(filters.PHOTO, handle_photo_message))
    
    # Start the bot
    logger.info("Starting bot polling...")
    app.run_polling()


if __name__ == "__main__":
    main()
