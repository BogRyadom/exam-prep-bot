"""
Stats handler: /stats command to show user progress and statistics.
"""

import logging
from telegram import Update
from telegram.ext import ContextTypes
from telegram.constants import ParseMode

from ..messages import (
    STATS_HEADER, STATS_OVERALL, STATS_QUIZ,
    STATS_CURRENT_AFFAIRS, STATS_STREAK, STATS_WEAK_TOPICS,
    STATS_NO_DATA, ERROR_DATABASE
)
from core.stats import StatsEngine
from db.client import DatabaseClient

logger = logging.getLogger(__name__)


async def stats_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    Handle /stats command to show user statistics.
    
    Args:
        update: Telegram update object
        context: Telegram context object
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
            return
        
        # Show loading message
        loading_msg = await update.message.reply_text(
            "📊 Loading your stats... Please wait."
        )
        
        try:
            # Get stats
            stats_engine = StatsEngine(db_client)
            
            overall_stats = await stats_engine.get_overall_stats(user_obj.id)
            quiz_stats = await stats_engine.get_overall_stats(user_obj.id)  # Quiz is the same as overall
            ca_stats = await stats_engine.get_current_affairs_stats(user_obj.id)
            streak = await stats_engine.get_streak(user_obj.id)
            weak_topics = await stats_engine.get_weak_topics(user_obj.id)
            
            # Build stats message
            if overall_stats["total_attempts"] == 0:
                stats_text = STATS_HEADER + STATS_NO_DATA
            else:
                # Overall stats
                stats_text = STATS_HEADER
                stats_text += STATS_OVERALL.format(
                    accuracy=int(overall_stats["accuracy_percentage"]),
                    accuracy_text=overall_stats["accuracy_text"],
                    total=overall_stats["total_attempts"]
                )
                
                # Quiz stats
                stats_text += "\n" + STATS_QUIZ.format(
                    accuracy=int(quiz_stats["accuracy_percentage"]),
                    accuracy_text=quiz_stats["accuracy_text"]
                )
                
                # Current affairs stats
                if ca_stats["total_attempts"] > 0:
                    stats_text += STATS_CURRENT_AFFAIRS.format(
                        accuracy=int(ca_stats["accuracy_percentage"]),
                        accuracy_text=ca_stats["accuracy_text"]
                    )
                
                # Streak
                stats_text += STATS_STREAK.format(streak=streak)
                
                # Weak topics
                if weak_topics:
                    weak_topics_text = "\n".join([
                        f"  • {topic}: {accuracy:.0f}%"
                        for topic, accuracy in weak_topics
                    ])
                    stats_text += "\n" + STATS_WEAK_TOPICS.format(
                        weak_topics=weak_topics_text
                    )
                else:
                    stats_text += "\n⭐ No weak topics detected! Keep it up!"
            
            # Delete loading message and send stats
            await loading_msg.delete()
            await update.message.reply_text(
                stats_text,
                parse_mode=ParseMode.HTML
            )
            
            logger.info(f"Stats shown for user {user.id}")
            
        except Exception as e:
            logger.error(f"Error calculating stats: {e}")
            await loading_msg.delete()
            await update.message.reply_text(ERROR_DATABASE)
    
    except Exception as e:
        logger.error(f"Error in stats command: {e}")
        await update.message.reply_text(
            "❌ Error loading stats. Please try again."
        )
