"""
Onboarding handler: /start command, exam selection, and initial setup.
"""

import logging
from telegram import Update
from telegram.ext import ContextTypes, ConversationHandler
from telegram.constants import ParseMode

from ..messages import START_MESSAGE, EXAM_SELECTED_MESSAGE
from ..keyboards import get_exam_selection_keyboard
from db.client import DatabaseClient

logger = logging.getLogger(__name__)

# Conversation states
CHOOSING_EXAM = 1


async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """
    Handle /start command.
    
    Args:
        update: Telegram update object
        context: Telegram context object
        
    Returns:
        Next conversation state
    """
    try:
        user = update.effective_user
        
        await update.message.reply_text(
            START_MESSAGE,
            reply_markup=get_exam_selection_keyboard(),
            parse_mode=ParseMode.HTML
        )
        
        logger.info(f"User {user.id} started the bot")
        return CHOOSING_EXAM
        
    except Exception as e:
        logger.error(f"Error in start command: {e}")
        await update.message.reply_text(
            f"❌ Something went wrong. Please try again."
        )
        return ConversationHandler.END


async def exam_selection_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """
    Handle exam selection via inline keyboard.
    
    Args:
        update: Telegram update object
        context: Telegram context object
        
    Returns:
        Next conversation state
    """
    try:
        query = update.callback_query
        await query.answer()
        
        user = update.effective_user
        callback_data = query.data
        
        # Map callback to exam type
        exam_map = {
            "exam_ssc": "SSC",
            "exam_ibps": "IBPS",
            "exam_rrb": "RRB"
        }
        
        exam_type = exam_map.get(callback_data)
        if not exam_type:
            await query.edit_message_text(
                "❌ Invalid exam selection. Please try again."
            )
            return CHOOSING_EXAM
        
        # Get database client from context
        db_client: DatabaseClient = context.bot_data.get("db_client")
        if not db_client:
            logger.error("Database client not found in context")
            await query.edit_message_text(
                "❌ System error. Please try again."
            )
            return ConversationHandler.END
        
        # Create or update user in database
        await db_client.get_or_create_user(
            telegram_id=user.id,
            username=user.username,
            exam_type=exam_type
        )
        
        # Send confirmation
        await query.edit_message_text(
            EXAM_SELECTED_MESSAGE.format(exam_type=exam_type),
            parse_mode=ParseMode.HTML
        )
        
        # Store exam type in user context for later use
        context.user_data["exam_type"] = exam_type
        
        logger.info(f"User {user.id} selected exam: {exam_type}")
        return ConversationHandler.END
        
    except Exception as e:
        logger.error(f"Error in exam selection: {e}")
        await query.edit_message_text(
            "❌ Something went wrong. Please try /start again."
        )
        return ConversationHandler.END
