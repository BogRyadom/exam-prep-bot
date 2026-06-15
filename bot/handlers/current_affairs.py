"""
Current affairs handler: /currentaffairs command for daily current affairs quiz.
"""

import logging
import asyncio
from telegram import Update
from telegram.ext import ContextTypes, ConversationHandler
from telegram.constants import ParseMode

from ..messages import (
    CURRENT_AFFAIRS_INSTRUCTIONS, CURRENT_AFFAIRS_QUESTION,
    QUIZ_CORRECT, QUIZ_WRONG, EXPLANATION_TEXT,
    CURRENT_AFFAIRS_SUMMARY, ERROR_API
)
from ..keyboards import get_current_affairs_answer_keyboard
from core.current_affairs import CurrentAffairsEngine
from core.ai_client import AIClient
from db.client import DatabaseClient

logger = logging.getLogger(__name__)

# Conversation states
CA_IN_PROGRESS = 1


async def current_affairs_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """
    Handle /currentaffairs command to start current affairs quiz.
    
    Args:
        update: Telegram update object
        context: Telegram context object
        
    Returns:
        Next conversation state
    """
    try:
        user = update.effective_user
        
        # Verify user exists
        db_client: DatabaseClient = context.bot_data.get("db_client")
        user_obj = await db_client.get_user_by_telegram_id(user.id)
        
        if not user_obj:
            await update.message.reply_text(
                "❌ Please use /start to set up your profile first."
            )
            return ConversationHandler.END
        
        # Initialize current affairs engine
        ai_client: AIClient = context.bot_data.get("ai_client")
        ca_engine = CurrentAffairsEngine(ai_client)
        
        # Generate quiz
        await update.message.reply_text(
            "🔄 Generating current affairs questions... Please wait.",
            parse_mode=ParseMode.HTML
        )
        
        try:
            quiz_data = await ca_engine.generate_current_affairs_quiz()
            questions = quiz_data.get("questions", [])
            
            if not questions or len(questions) == 0:
                await update.message.reply_text(
                    "❌ Couldn't generate current affairs questions. Please try again."
                )
                return ConversationHandler.END
        except Exception as e:
            logger.error(f"Error generating current affairs: {e}")
            await update.message.reply_text(ERROR_API)
            return ConversationHandler.END
        
        # Store quiz in context
        context.user_data["ca_questions"] = questions
        context.user_data["ca_current_index"] = 0
        context.user_data["ca_answers"] = []
        context.user_data["user_id"] = user_obj.id
        context.user_data["db_client"] = db_client
        
        # Send quiz header
        await update.message.reply_text(
            CURRENT_AFFAIRS_INSTRUCTIONS,
            parse_mode=ParseMode.HTML
        )
        
        # Send first question
        await send_ca_question(update, context)
        
        logger.info(f"Current affairs quiz started for user {user.id}")
        return CA_IN_PROGRESS
        
    except Exception as e:
        logger.error(f"Error in current affairs command: {e}")
        await update.message.reply_text(
            "❌ Error starting current affairs quiz. Please try again."
        )
        return ConversationHandler.END


async def send_ca_question(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    Send the current current affairs question to the user.
    
    Args:
        update: Telegram update object
        context: Telegram context object
    """
    try:
        questions = context.user_data.get("ca_questions", [])
        index = context.user_data.get("ca_current_index", 0)
        
        if index >= len(questions):
            # Quiz complete, show results
            await show_ca_results(update, context)
            return
        
        question_data = questions[index]
        question_num = index + 1
        
        # Format question
        question_text = CURRENT_AFFAIRS_QUESTION.format(
            number=question_num,
            question=question_data.get("question", "")
        )
        
        # Build options text
        options = question_data.get("options", {})
        options_text = "\n".join([
            f"{option}: {options.get(option, '')}"
            for option in ["A", "B", "C", "D"]
        ])
        
        full_text = f"{question_text}\n\n{options_text}"
        
        # Send question with keyboard
        if update.callback_query:
            await update.callback_query.edit_message_text(
                full_text,
                reply_markup=get_current_affairs_answer_keyboard(),
                parse_mode=ParseMode.HTML
            )
        else:
            await update.message.reply_text(
                full_text,
                reply_markup=get_current_affairs_answer_keyboard(),
                parse_mode=ParseMode.HTML
            )
        
    except Exception as e:
        logger.error(f"Error sending CA question: {e}")
        if update.callback_query:
            await update.callback_query.edit_message_text(
                "❌ Error loading question. Please try again."
            )


async def ca_answer_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """
    Handle current affairs answer selection via inline keyboard.
    
    Args:
        update: Telegram update object
        context: Telegram context object
        
    Returns:
        Next conversation state
    """
    try:
        query = update.callback_query
        await query.answer()
        
        callback_data = query.data
        
        # Parse answer
        answer_map = {
            "ca_answer_a": "A",
            "ca_answer_b": "B",
            "ca_answer_c": "C",
            "ca_answer_d": "D"
        }
        
        user_answer = answer_map.get(callback_data)
        if not user_answer:
            return CA_IN_PROGRESS
        
        questions = context.user_data.get("ca_questions", [])
        index = context.user_data.get("ca_current_index", 0)
        
        if index >= len(questions):
            return CA_IN_PROGRESS
        
        question_data = questions[index]
        correct_answer = question_data.get("correct", "")
        
        # Validate answer
        ca_engine = CurrentAffairsEngine(None)
        is_correct = ca_engine.validate_answer(user_answer, correct_answer)
        
        # Store answer
        context.user_data["ca_answers"].append({
            "question": question_data,
            "user_answer": user_answer,
            "is_correct": is_correct
        })
        
        # Save to database
        db_client: DatabaseClient = context.user_data.get("db_client")
        user_id: int = context.user_data.get("user_id")
        
        await db_client.save_current_affairs_attempt(
            user_id=user_id,
            question_text=question_data.get("question", ""),
            topic=question_data.get("topic", ""),
            user_answer=user_answer,
            correct_answer=correct_answer,
            is_correct=is_correct
        )
        
        # Show feedback
        feedback = QUIZ_CORRECT if is_correct else QUIZ_WRONG
        explanation = f"\n\n📖 Explanation: {question_data.get('explanation', '')}\nTopic: {question_data.get('topic', '')}"
        
        await query.edit_message_text(
            feedback + explanation,
            parse_mode=ParseMode.HTML
        )
        
        # Record daily attempt
        from datetime import date
        await db_client.record_daily_attempt(user_id, date.today())
        
        # Move to next question
        context.user_data["ca_current_index"] = index + 1
        
        # Small delay before showing next question
        await asyncio.sleep(2)
        
        # Send next question or results
        if index + 1 >= len(questions):
            await show_ca_results(update, context)
            return ConversationHandler.END
        else:
            await send_ca_question(update, context)
            return CA_IN_PROGRESS
        
    except Exception as e:
        logger.error(f"Error in CA answer callback: {e}")
        await query.edit_message_text(
            "❌ Error processing answer. Please try again."
        )
        return CA_IN_PROGRESS


async def show_ca_results(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    Show current affairs quiz results summary.
    
    Args:
        update: Telegram update object
        context: Telegram context object
    """
    try:
        answers = context.user_data.get("ca_answers", [])
        
        if not answers:
            await update.callback_query.edit_message_text(
                "❌ No answers recorded. Please try again."
            )
            return
        
        correct = sum(1 for a in answers if a["is_correct"])
        total = len(answers)
        accuracy = int((correct / total * 100)) if total > 0 else 0
        
        accuracy_breakdown = f"Accuracy: {accuracy}% ({correct}/{total})"
        
        result_text = CURRENT_AFFAIRS_SUMMARY.format(
            score=correct,
            accuracy_breakdown=accuracy_breakdown
        )
        
        await update.callback_query.edit_message_text(
            result_text,
            parse_mode=ParseMode.HTML
        )
        
        logger.info(f"CA quiz results shown: {correct}/{total}")
        
    except Exception as e:
        logger.error(f"Error showing CA results: {e}")
        await update.callback_query.edit_message_text(
            "❌ Error showing results. Please try again."
        )
