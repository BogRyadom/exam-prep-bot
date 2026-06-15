"""
Supabase database client for all PostgreSQL operations.
All database access goes through this layer.
"""

import logging
from datetime import datetime, date
from typing import Optional, Any

from supabase import create_client, Client

from .models import User, QuizAttempt, CurrentAffairsAttempt, DailyStreak

logger = logging.getLogger(__name__)


class DatabaseClient:
    """Client for Supabase PostgreSQL database."""

    def __init__(self, supabase_url: str, supabase_key: str):
        """
        Initialize the database client.
        
        Args:
            supabase_url: Supabase project URL
            supabase_key: Supabase API key
        """
        self.client: Client = create_client(supabase_url, supabase_key)
        logger.info("Database client initialized")

    async def get_or_create_user(
        self, 
        telegram_id: int, 
        username: Optional[str],
        exam_type: str
    ) -> User:
        """
        Get or create a user.
        
        Args:
            telegram_id: Telegram user ID
            username: Telegram username
            exam_type: Selected exam type (SSC, IBPS, RRB)
            
        Returns:
            User object
        """
        try:
            # Try to get existing user
            response = self.client.table("users").select("*").eq(
                "telegram_id", telegram_id
            ).execute()
            
            if response.data:
                user_data = response.data[0]
                return User(
                    id=user_data["id"],
                    telegram_id=user_data["telegram_id"],
                    username=user_data["username"],
                    exam_type=user_data["exam_type"],
                    created_at=datetime.fromisoformat(user_data["created_at"])
                )
            
            # Create new user
            response = self.client.table("users").insert({
                "telegram_id": telegram_id,
                "username": username,
                "exam_type": exam_type,
                "created_at": datetime.utcnow().isoformat()
            }).execute()
            
            user_data = response.data[0]
            logger.info(f"Created new user: {telegram_id}")
            return User(
                id=user_data["id"],
                telegram_id=user_data["telegram_id"],
                username=user_data["username"],
                exam_type=user_data["exam_type"],
                created_at=datetime.fromisoformat(user_data["created_at"])
            )
            
        except Exception as e:
            logger.error(f"Error getting/creating user: {e}")
            raise

    async def get_user_by_telegram_id(self, telegram_id: int) -> Optional[User]:
        """
        Get user by telegram ID.
        
        Args:
            telegram_id: Telegram user ID
            
        Returns:
            User object or None
        """
        try:
            response = self.client.table("users").select("*").eq(
                "telegram_id", telegram_id
            ).execute()
            
            if response.data:
                user_data = response.data[0]
                return User(
                    id=user_data["id"],
                    telegram_id=user_data["telegram_id"],
                    username=user_data["username"],
                    exam_type=user_data["exam_type"],
                    created_at=datetime.fromisoformat(user_data["created_at"])
                )
            return None
            
        except Exception as e:
            logger.error(f"Error getting user: {e}")
            raise

    async def save_quiz_attempt(
        self,
        user_id: int,
        question_text: str,
        topic: str,
        subtopic: Optional[str],
        user_answer: Optional[str],
        correct_answer: str,
        is_correct: bool
    ) -> QuizAttempt:
        """
        Save a quiz attempt.
        
        Args:
            user_id: User ID
            question_text: The question text
            topic: Question topic
            subtopic: Question subtopic
            user_answer: User's answer (A, B, C, D)
            correct_answer: Correct answer (A, B, C, D)
            is_correct: Whether answer is correct
            
        Returns:
            QuizAttempt object
        """
        try:
            response = self.client.table("quiz_attempts").insert({
                "user_id": user_id,
                "question_text": question_text,
                "topic": topic,
                "subtopic": subtopic,
                "user_answer": user_answer,
                "correct_answer": correct_answer,
                "is_correct": is_correct,
                "timestamp": datetime.utcnow().isoformat()
            }).execute()
            
            data = response.data[0]
            logger.info(f"Saved quiz attempt for user {user_id}")
            return QuizAttempt(
                id=data["id"],
                user_id=data["user_id"],
                question_text=data["question_text"],
                topic=data["topic"],
                subtopic=data["subtopic"],
                user_answer=data["user_answer"],
                correct_answer=data["correct_answer"],
                is_correct=data["is_correct"],
                timestamp=datetime.fromisoformat(data["timestamp"])
            )
            
        except Exception as e:
            logger.error(f"Error saving quiz attempt: {e}")
            raise

    async def get_quiz_attempts(
        self,
        user_id: int,
        limit: Optional[int] = None
    ) -> list[QuizAttempt]:
        """
        Get quiz attempts for a user.
        
        Args:
            user_id: User ID
            limit: Optional limit on number of records
            
        Returns:
            List of QuizAttempt objects
        """
        try:
            query = self.client.table("quiz_attempts").select("*").eq(
                "user_id", user_id
            ).order("timestamp", desc=True)
            
            if limit:
                query = query.limit(limit)
            
            response = query.execute()
            
            attempts = []
            for data in response.data:
                attempts.append(QuizAttempt(
                    id=data["id"],
                    user_id=data["user_id"],
                    question_text=data["question_text"],
                    topic=data["topic"],
                    subtopic=data["subtopic"],
                    user_answer=data["user_answer"],
                    correct_answer=data["correct_answer"],
                    is_correct=data["is_correct"],
                    timestamp=datetime.fromisoformat(data["timestamp"])
                ))
            
            return attempts
            
        except Exception as e:
            logger.error(f"Error getting quiz attempts: {e}")
            raise

    async def save_current_affairs_attempt(
        self,
        user_id: int,
        question_text: str,
        topic: str,
        user_answer: Optional[str],
        correct_answer: str,
        is_correct: bool
    ) -> CurrentAffairsAttempt:
        """
        Save a current affairs attempt.
        
        Args:
            user_id: User ID
            question_text: The question text
            topic: Question topic
            user_answer: User's answer (A, B, C, D)
            correct_answer: Correct answer (A, B, C, D)
            is_correct: Whether answer is correct
            
        Returns:
            CurrentAffairsAttempt object
        """
        try:
            response = self.client.table("current_affairs_attempts").insert({
                "user_id": user_id,
                "question_text": question_text,
                "topic": topic,
                "user_answer": user_answer,
                "correct_answer": correct_answer,
                "is_correct": is_correct,
                "timestamp": datetime.utcnow().isoformat()
            }).execute()
            
            data = response.data[0]
            logger.info(f"Saved current affairs attempt for user {user_id}")
            return CurrentAffairsAttempt(
                id=data["id"],
                user_id=data["user_id"],
                question_text=data["question_text"],
                topic=data["topic"],
                user_answer=data["user_answer"],
                correct_answer=data["correct_answer"],
                is_correct=data["is_correct"],
                timestamp=datetime.fromisoformat(data["timestamp"])
            )
            
        except Exception as e:
            logger.error(f"Error saving current affairs attempt: {e}")
            raise

    async def get_current_affairs_attempts(
        self,
        user_id: int,
        limit: Optional[int] = None
    ) -> list[CurrentAffairsAttempt]:
        """
        Get current affairs attempts for a user.
        
        Args:
            user_id: User ID
            limit: Optional limit on number of records
            
        Returns:
            List of CurrentAffairsAttempt objects
        """
        try:
            query = self.client.table("current_affairs_attempts").select("*").eq(
                "user_id", user_id
            ).order("timestamp", desc=True)
            
            if limit:
                query = query.limit(limit)
            
            response = query.execute()
            
            attempts = []
            for data in response.data:
                attempts.append(CurrentAffairsAttempt(
                    id=data["id"],
                    user_id=data["user_id"],
                    question_text=data["question_text"],
                    topic=data["topic"],
                    user_answer=data["user_answer"],
                    correct_answer=data["correct_answer"],
                    is_correct=data["is_correct"],
                    timestamp=datetime.fromisoformat(data["timestamp"])
                ))
            
            return attempts
            
        except Exception as e:
            logger.error(f"Error getting current affairs attempts: {e}")
            raise

    async def record_daily_attempt(self, user_id: int, attempt_date: date) -> DailyStreak:
        """
        Record a daily attempt for streak tracking.
        
        Args:
            user_id: User ID
            attempt_date: Date of attempt
            
        Returns:
            DailyStreak object
        """
        try:
            date_str = attempt_date.isoformat()
            
            # Try to get existing record
            response = self.client.table("daily_streaks").select("*").eq(
                "user_id", user_id
            ).eq("date", date_str).execute()
            
            if response.data:
                return DailyStreak(
                    id=response.data[0]["id"],
                    user_id=response.data[0]["user_id"],
                    date=response.data[0]["date"],
                    attempted=response.data[0]["attempted"]
                )
            
            # Create new record
            response = self.client.table("daily_streaks").insert({
                "user_id": user_id,
                "date": date_str,
                "attempted": True
            }).execute()
            
            data = response.data[0]
            logger.info(f"Recorded daily attempt for user {user_id}")
            return DailyStreak(
                id=data["id"],
                user_id=data["user_id"],
                date=data["date"],
                attempted=data["attempted"]
            )
            
        except Exception as e:
            logger.error(f"Error recording daily attempt: {e}")
            raise

    async def get_streak_count(self, user_id: int) -> int:
        """
        Get current streak count for a user.
        
        Args:
            user_id: User ID
            
        Returns:
            Number of consecutive days with attempts
        """
        try:
            response = self.client.table("daily_streaks").select("*").eq(
                "user_id", user_id
            ).order("date", desc=True).execute()
            
            if not response.data:
                return 0
            
            from datetime import timedelta
            
            streak = 0
            today = date.today()
            
            for record in response.data:
                record_date = datetime.fromisoformat(record["date"]).date()
                expected_date = today - timedelta(days=streak)
                
                if record_date == expected_date:
                    streak += 1
                else:
                    break
            
            return streak
            
        except Exception as e:
            logger.error(f"Error getting streak count: {e}")
            raise
