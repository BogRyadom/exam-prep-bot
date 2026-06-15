"""
Quiz handler: /quiz command, question delivery, answer validation, and results.
"""

import logging
import json
from telegram import Update
from telegram.ext import ContextTypes, ConversationHandler
from telegram.constants import ParseMode

from ..messages import (
    QUIZ_INSTRUCTIONS, QUIZ_QUESTION, QUIZ_CORRECT, QUIZ_WRONG,
    EXPLANATION_TEXT, QUIZ_SUMMARY, ERROR_QUIZ_GENERATION, ERROR_API
)
from ..keyboards import get_quiz_answer_keyboard
from core.quiz_engine import QuizEngine
from core.ai_client import AIClient
from db.client import DatabaseClient

logger = logging.getLogger(__name__)

# Conversation states
QUIZ_IN_PROGRESS = 1


async def quiz_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """
    Handle /quiz command to start a new quiz.
    
    Args:
        update: Telegram update object
        context: Telegram context object
        
    Returns:
        Next conversation state
    """
    try:
        user = update.effective_user
        
        # Get exam type from database
        db_client: DatabaseClient = context.bot_data.get("db_client")
        user_obj = await db_client.get_user_by_telegram_id(user.id)
        
        if not user_obj:
            await update.message.reply_text(
                "❌ Please use /start to set up your profile first."
            )
            return ConversationHandler.END
        
        # Initialize quiz
        ai_client: AIClient = context.bot_data.get("ai_client")
        quiz_engine = QuizEngine(ai_client)
        
        # Generate quiz
        await update.message.reply_text(
            "🔄 Generating your quiz... Please wait.",
            parse_mode=ParseMode.HTML
        )
        
        try:
            quiz_data = await quiz_engine.generate_quiz(user_obj.exam_type)
            questions = quiz_data.get("questions", [])
            
            if not questions or len(questions) == 0:
                await update.message.reply_text(ERROR_QUIZ_GENERATION)
                return ConversationHandler.END
        except Exception as e:
            logger.error(f"Error generating quiz: {e}")
            await update.message.reply_text(ERROR_API)
            return ConversationHandler.END
        
        # Store quiz in context
        context.user_data["quiz_questions"] = questions
        context.user_data["quiz_current_index"] = 0
        context.user_data["quiz_answers"] = []
        context.user_data["user_id"] = user_obj.id
        context.user_data["db_client"] = db_client
        
        # Send quiz header
        await update.message.reply_text(
            QUIZ_INSTRUCTIONS,
            parse_mode=ParseMode.HTML
        )
        
        # Send first question
        await send_quiz_question(update, context)
        
        logger.info(f"Quiz started for user {user.id}")
        return QUIZ_IN_PROGRESS
        
    except Exception as e:
        logger.error(f"Error in quiz command: {e}")
        await update.message.reply_text(
            "❌ Error starting quiz. Please try again."
        )
        return ConversationHandler.END


async def send_quiz_question(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    Send the current quiz question to the user.
    
    Args:
        update: Telegram update object
        context: Telegram context object
    """
    try:
        questions = context.user_data.get("quiz_questions", [])
        index = context.user_data.get("quiz_current_index", 0)
        
        if index >= len(questions):
            # Quiz complete, show results
            await show_quiz_results(update, context)
            return
        
        question_data = questions[index]
        question_num = index + 1
        
        # Format question
        question_text = QUIZ_QUESTION.format(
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
        await update.callback_query.edit_message_text(
            full_text,
            reply_markup=get_quiz_answer_keyboard(),
            parse_mode=ParseMode.HTML
        ) if update.callback_query else await update.message.reply_text(
            full_text,
            reply_markup=get_quiz_answer_keyboard(),
            parse_mode=ParseMode.HTML
        )
        
    except Exception as e:
        logger.error(f"Error sending quiz question: {e}")
        if update.callback_query:
            await update.callback_query.edit_message_text(
                "❌ Error loading question. Please try again."
            )


async def quiz_answer_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """
    Handle quiz answer selection via inline keyboard.
    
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
            "answer_a": "A",
            "answer_b": "B",
            "answer_c": "C",
            "answer_d": "D"
        }
        
        user_answer = answer_map.get(callback_data)
        if not user_answer:
            return QUIZ_IN_PROGRESS
        
        questions = context.user_data.get("quiz_questions", [])
        index = context.user_data.get("quiz_current_index", 0)
        
        if index >= len(questions):
            return QUIZ_IN_PROGRESS
        
        question_data = questions[index]
        correct_answer = question_data.get("correct", "")
        
        # Validate answer
        quiz_engine = QuizEngine(None)
        is_correct = quiz_engine.validate_answer(user_answer, correct_answer)
        
        # Store answer
        context.user_data["quiz_answers"].append({
            "question": question_data,
            "user_answer": user_answer,
            "is_correct": is_correct
        })
        
        # Save to database
        db_client: DatabaseClient = context.user_data.get("db_client")
        user_id: int = context.user_data.get("user_id")
        
        await db_client.save_quiz_attempt(
            user_id=user_id,
            question_text=question_data.get("question", ""),
            topic=question_data.get("topic", ""),
            subtopic=question_data.get("subtopic", ""),
            user_answer=user_answer,
            correct_answer=correct_answer,
            is_correct=is_correct
        )
        
        # Show feedback
        feedback = QUIZ_CORRECT if is_correct else QUIZ_WRONG
        explanation = EXPLANATION_TEXT.format(
            explanation=question_data.get("explanation", ""),
            topic=question_data.get("topic", ""),
            subtopic=question_data.get("subtopic", "")
        )
        
        await query.edit_message_text(
            feedback + explanation,
            parse_mode=ParseMode.HTML
        )
        
        # Record daily attempt
        from datetime import date
        await db_client.record_daily_attempt(user_id, date.today())
        
        # Move to next question
        context.user_data["quiz_current_index"] = index + 1
        
        # Small delay before showing next question
        import asyncio
        await asyncio.sleep(2)
        
        # Send next question or results
        if index + 1 >= len(questions):
            await show_quiz_results(update, context)
            return ConversationHandler.END
        else:
            await send_quiz_question(update, context)
            return QUIZ_IN_PROGRESS
        
    except Exception as e:
        logger.error(f"Error in quiz answer callback: {e}")
        await query.edit_message_text(
            "❌ Error processing answer. Please try again."
        )
        return QUIZ_IN_PROGRESS


async def show_quiz_results(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    Show quiz results summary.
    
    Args:
        update: Telegram update object
        context: Telegram context object
    """
    try:
        answers = context.user_data.get("quiz_answers", [])
        
        if not answers:
            await update.callback_query.edit_message_text(
                "❌ No answers recorded. Please try again."
            )
            return
        
        correct = sum(1 for a in answers if a["is_correct"])
        total = len(answers)
        accuracy = int((correct / total * 100)) if total > 0 else 0
        
        # Get weak topics
        topic_scores = {}
        for answer in answers:
            topic = answer["question"].get("topic", "Unknown")
            if topic not in topic_scores:
                topic_scores[topic] = {"correct": 0, "total": 0}
            topic_scores[topic]["total"] += 1
            if answer["is_correct"]:
                topic_scores[topic]["correct"] += 1
        
        weak_topics = sorted(
            [(t, int((s["correct"]/s["total"]*100))) for t, s in topic_scores.items()],
            key=lambda x: x[1]
        )[:2]
        
        weak_topics_text = ", ".join([f"{t} ({a}%)" for t, a in weak_topics]) if weak_topics else "None"
        
        accuracy_breakdown = f"Accuracy: {accuracy}% ({correct}/{total})"
        
        result_text = QUIZ_SUMMARY.format(
            score=correct,
            accuracy_breakdown=accuracy_breakdown,
            weak_topics=weak_topics_text
        )
        
        await update.callback_query.edit_message_text(
            result_text,
            parse_mode=ParseMode.HTML
        )
        
        logger.info(f"Quiz results shown: {correct}/{total} for user")
        
    except Exception as e:
        logger.error(f"Error showing quiz results: {e}")
        await update.callback_query.edit_message_text(
            "❌ Error showing results. Please try again."
        )
