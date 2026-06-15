"""
Doubt handler: /doubt command and image-based doubt solving via Claude vision API.
"""

import logging
import base64
import io
from telegram import Update
from telegram.ext import ContextTypes
from telegram.constants import ParseMode

from ..messages import (
    DOUBT_RECEIVING, DOUBT_SOLUTION, DOUBT_ERROR,
    DOUBT_INVALID_FILE, ERROR_API
)
from core.ai_client import AIClient
from db.client import DatabaseClient

logger = logging.getLogger(__name__)


async def doubt_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    Handle /doubt command with text-based doubt solving.
    
    Args:
        update: Telegram update object
        context: Telegram context object
    """
    try:
        user = update.effective_user
        
        # Check if text follows the command
        if not context.args:
            await update.message.reply_text(
                "📸 Please send me a question photo, or follow /doubt with your question text.\n\n"
                "Example: /doubt What is the capital of India?"
            )
            return
        
        # Get question text
        question_text = " ".join(context.args)
        
        # Verify user exists
        db_client: DatabaseClient = context.bot_data.get("db_client")
        user_obj = await db_client.get_user_by_telegram_id(user.id)
        
        if not user_obj:
            await update.message.reply_text(
                "❌ Please use /start to set up your profile first."
            )
            return
        
        # Solve doubt with text
        await solve_doubt_text(update, context, question_text)
        
    except Exception as e:
        logger.error(f"Error in doubt command: {e}")
        await update.message.reply_text(
            "❌ Error processing doubt. Please try again."
        )


async def handle_photo_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    Handle incoming photo messages for doubt solving.
    
    Args:
        update: Telegram update object
        context: Telegram context object
    """
    try:
        user = update.effective_user
        message = update.message
        
        # Verify user exists
        db_client: DatabaseClient = context.bot_data.get("db_client")
        user_obj = await db_client.get_user_by_telegram_id(user.id)
        
        if not user_obj:
            await update.message.reply_text(
                "❌ Please use /start to set up your profile first."
            )
            return
        
        # Get photo
        if not message.photo:
            await update.message.reply_text(DOUBT_INVALID_FILE)
            return
        
        photo = message.photo[-1]  # Get highest resolution
        
        # Show loading message
        loading_msg = await update.message.reply_text(DOUBT_RECEIVING)
        
        try:
            # Download photo
            file = await context.bot.get_file(photo.file_id)
            photo_data = await file.download_as_bytearray()
            
            # Convert to base64
            image_base64 = base64.b64encode(photo_data).decode('utf-8')
            
            # Determine MIME type
            mime_type = "image/jpeg"  # Default
            if photo.file_name and photo.file_name.lower().endswith('.png'):
                mime_type = "image/png"
            elif photo.file_name and photo.file_name.lower().endswith('.webp'):
                mime_type = "image/webp"
            
            # Solve doubt with image
            ai_client: AIClient = context.bot_data.get("ai_client")
            
            try:
                solution = await ai_client.solve_doubt_with_image(image_base64, mime_type)
                
                # Delete loading message
                await loading_msg.delete()
                
                # Send solution
                solution_text = DOUBT_SOLUTION.format(solution=solution)
                
                # Split if too long
                max_length = 4096
                if len(solution_text) > max_length:
                    for i in range(0, len(solution_text), max_length):
                        await update.message.reply_text(
                            solution_text[i:i+max_length],
                            parse_mode=ParseMode.HTML
                        )
                else:
                    await update.message.reply_text(
                        solution_text,
                        parse_mode=ParseMode.HTML
                    )
                
                logger.info(f"Doubt solved for user {user.id} with image")
                
            except Exception as e:
                logger.error(f"Error solving doubt with image: {e}")
                await loading_msg.delete()
                
                if "blurry" in str(e).lower() or "unclear" in str(e).lower():
                    await update.message.reply_text(DOUBT_ERROR)
                else:
                    await update.message.reply_text(ERROR_API)
        
        except Exception as e:
            logger.error(f"Error downloading/processing photo: {e}")
            await loading_msg.delete()
            await update.message.reply_text(
                "❌ Error processing image. Please try again with a clearer photo."
            )
    
    except Exception as e:
        logger.error(f"Error handling photo message: {e}")
        await update.message.reply_text(
            "❌ Error processing photo. Please try again."
        )


async def solve_doubt_text(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
    question_text: str
) -> None:
    """
    Solve a doubt using text-based question.
    
    Args:
        update: Telegram update object
        context: Telegram context object
        question_text: The question text
    """
    try:
        # Show loading message
        loading_msg = await update.message.reply_text(
            "🤔 Analyzing your question... Please wait."
        )
        
        ai_client: AIClient = context.bot_data.get("ai_client")
        
        try:
            solution = await ai_client.solve_doubt_with_text(question_text)
            
            # Delete loading message
            await loading_msg.delete()
            
            # Send solution
            solution_text = DOUBT_SOLUTION.format(solution=solution)
            
            # Split if too long
            max_length = 4096
            if len(solution_text) > max_length:
                for i in range(0, len(solution_text), max_length):
                    await update.message.reply_text(
                        solution_text[i:i+max_length],
                        parse_mode=ParseMode.HTML
                    )
            else:
                await update.message.reply_text(
                    solution_text,
                    parse_mode=ParseMode.HTML
                )
            
            logger.info(f"Doubt solved for user {update.effective_user.id} with text")
            
        except Exception as e:
            logger.error(f"Error solving doubt with text: {e}")
            await loading_msg.delete()
            await update.message.reply_text(ERROR_API)
    
    except Exception as e:
        logger.error(f"Error in solve_doubt_text: {e}")
        await update.message.reply_text(
            "❌ Error processing doubt. Please try again."
        )
