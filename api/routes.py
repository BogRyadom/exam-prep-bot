"""
FastAPI routes: REST endpoints for web app integration.
All endpoints call core/ functions, same as the bot handlers.
"""

import logging
import time
from fastapi import APIRouter, HTTPException, Path, Depends
from pydantic import BaseModel
from typing import Optional, Any

from core.quiz_engine import QuizEngine
from core.current_affairs import CurrentAffairsEngine
from core.stats import StatsEngine
from core.ai_client import AIClient
from db.client import DatabaseClient

logger = logging.getLogger(__name__)

router = APIRouter()

# Pydantic models for request/response
class QuizStartRequest(BaseModel):
    """Request model for starting a quiz."""
    exam_type: str


class QuizAnswerRequest(BaseModel):
    """Request model for submitting quiz answer."""
    user_answer: str


class AnswerData(BaseModel):
    """Answer record."""
    user_answer: Optional[str]
    correct_answer: str
    is_correct: bool
    question_text: str
    topic: str
    subtopic: Optional[str] = None


class HistoryResponse(BaseModel):
    """Quiz attempt history."""
    total_attempts: int
    correct_answers: int
    accuracy_percentage: float
    recent_attempts: list[AnswerData]


class StatsResponse(BaseModel):
    """User statistics."""
    overall_accuracy: float
    quiz_accuracy: float
    current_affairs_accuracy: float
    streak_days: int
    topic_wise_accuracy: dict[str, float]
    weak_topics: list[tuple[str, float]]


@router.get("/health")
async def health_check() -> dict:
    """
    Health check endpoint.
    
    Returns:
        Health status
    """
    logger.info("Health check requested")
    return {"status": "ok", "service": "exam-prep-bot-api"}


@router.get("/users/{telegram_id}/stats")
async def get_user_stats(
    telegram_id: int = Path(..., gt=0),
) -> StatsResponse:
    """
    Get comprehensive user statistics.
    
    Args:
        telegram_id: User's Telegram ID
        
    Returns:
        User statistics
        
    Raises:
        HTTPException: If user not found
    """
    try:
        logger.info(f"Stats requested for user {telegram_id}")
        
        # Get clients from app state (set in main.py)
        from fastapi import Request
        # This will be called with the request context
        
        # For now, we'll import at function level to avoid circular imports
        from api.main import app
        if not hasattr(app.state, 'db_client'):
            raise HTTPException(status_code=503, detail="Database not initialized")
        
        db_client = app.state.db_client
        
        # Verify user exists
        user = await db_client.get_user_by_telegram_id(telegram_id)
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        # Get statistics
        stats_engine = StatsEngine(db_client)
        
        overall_stats = await stats_engine.get_overall_stats(user.id)
        ca_stats = await stats_engine.get_current_affairs_stats(user.id)
        topic_stats = await stats_engine.get_topic_wise_stats(user.id)
        weak_topics = await stats_engine.get_weak_topics(user.id)
        streak = await stats_engine.get_streak(user.id)
        
        # Convert topic stats to dict with percentages
        topic_accuracy = {
            topic: stats["accuracy_percentage"]
            for topic, stats in topic_stats.items()
        }
        
        return StatsResponse(
            overall_accuracy=overall_stats["accuracy_percentage"],
            quiz_accuracy=overall_stats["accuracy_percentage"],
            current_affairs_accuracy=ca_stats["accuracy_percentage"],
            streak_days=streak,
            topic_wise_accuracy=topic_accuracy,
            weak_topics=weak_topics
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting stats for user {telegram_id}: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.post("/users/{telegram_id}/quiz/start")
async def start_quiz(
    telegram_id: int = Path(..., gt=0),
    request: QuizStartRequest = None,
) -> dict:
    """
    Start a new quiz session.
    
    Args:
        telegram_id: User's Telegram ID
        request: Quiz start request with exam_type
        
    Returns:
        Quiz questions
        
    Raises:
        HTTPException: If user not found or quiz generation fails
    """
    try:
        logger.info(f"Quiz started for user {telegram_id}")
        
        # Get clients from app state
        from api.main import app
        if not hasattr(app.state, 'db_client'):
            raise HTTPException(status_code=503, detail="Database not initialized")
        
        db_client = app.state.db_client
        ai_client = app.state.ai_client
        
        # Verify user exists
        user = await db_client.get_user_by_telegram_id(telegram_id)
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        # Generate quiz
        quiz_engine = QuizEngine(ai_client)
        exam_type = request.exam_type if request else user.exam_type
        
        quiz_data = await quiz_engine.generate_quiz(exam_type)
        
        return {
            "quiz_id": f"quiz_{telegram_id}_{int(time.time())}",
            "exam_type": exam_type,
            "total_questions": len(quiz_data["questions"]),
            "questions": quiz_data["questions"]
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error starting quiz for user {telegram_id}: {e}")
        raise HTTPException(status_code=500, detail="Failed to generate quiz")


@router.get("/users/{telegram_id}/history")
async def get_user_history(
    telegram_id: int = Path(..., gt=0),
    limit: int = 50,
) -> HistoryResponse:
    """
    Get user's past quiz attempts.
    
    Args:
        telegram_id: User's Telegram ID
        limit: Maximum number of attempts to return
        
    Returns:
        Quiz history and statistics
        
    Raises:
        HTTPException: If user not found
    """
    try:
        logger.info(f"History requested for user {telegram_id}")
        
        # Get database client from app state
        from api.main import app
        if not hasattr(app.state, 'db_client'):
            raise HTTPException(status_code=503, detail="Database not initialized")
        
        db_client = app.state.db_client
        
        # Verify user exists
        user = await db_client.get_user_by_telegram_id(telegram_id)
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        # Get attempts
        attempts = await db_client.get_quiz_attempts(user.id, limit=limit)
        
        if not attempts:
            return HistoryResponse(
                total_attempts=0,
                correct_answers=0,
                accuracy_percentage=0.0,
                recent_attempts=[]
            )
        
        correct = sum(1 for a in attempts if a.is_correct)
        accuracy = (correct / len(attempts) * 100) if attempts else 0
        
        # Build response
        recent = [
            AnswerData(
                user_answer=a.user_answer,
                correct_answer=a.correct_answer,
                is_correct=a.is_correct,
                question_text=a.question_text,
                topic=a.topic,
                subtopic=a.subtopic
            )
            for a in attempts[:limit]
        ]
        
        return HistoryResponse(
            total_attempts=len(attempts),
            correct_answers=correct,
            accuracy_percentage=accuracy,
            recent_attempts=recent
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting history for user {telegram_id}: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.post("/users/{telegram_id}/current-affairs/start")
async def start_current_affairs(
    telegram_id: int = Path(..., gt=0),
) -> dict:
    """
    Start a current affairs quiz session.
    
    Args:
        telegram_id: User's Telegram ID
        
    Returns:
        Current affairs questions
        
    Raises:
        HTTPException: If user not found or quiz generation fails
    """
    try:
        logger.info(f"Current affairs quiz started for user {telegram_id}")
        
        # Get clients from app state
        from api.main import app
        if not hasattr(app.state, 'db_client'):
            raise HTTPException(status_code=503, detail="Database not initialized")
        
        db_client = app.state.db_client
        ai_client = app.state.ai_client
        
        # Verify user exists
        user = await db_client.get_user_by_telegram_id(telegram_id)
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        # Generate current affairs quiz
        ca_engine = CurrentAffairsEngine(ai_client)
        quiz_data = await ca_engine.generate_current_affairs_quiz()
        
        return {
            "quiz_id": f"ca_quiz_{telegram_id}_{int(time.time())}",
            "total_questions": len(quiz_data["questions"]),
            "questions": quiz_data["questions"]
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error starting current affairs for user {telegram_id}: {e}")
        raise HTTPException(status_code=500, detail="Failed to generate current affairs quiz")
