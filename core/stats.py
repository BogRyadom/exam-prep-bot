"""
Stats module: calculates and aggregates user statistics.
"""

import logging
from typing import Optional, Any
from collections import defaultdict

logger = logging.getLogger(__name__)


class StatsEngine:
    """Engine for calculating user statistics."""

    def __init__(self, db_client: "DatabaseClient"):
        """
        Initialize stats engine.
        
        Args:
            db_client: DatabaseClient instance for database access
        """
        self.db_client = db_client

    async def get_overall_stats(self, user_id: int) -> dict[str, Any]:
        """
        Get overall quiz statistics for a user.
        
        Args:
            user_id: User ID
            
        Returns:
            Dictionary with overall statistics
        """
        try:
            attempts = await self.db_client.get_quiz_attempts(user_id)
            
            total = len(attempts)
            if total == 0:
                return {
                    "total_attempts": 0,
                    "correct": 0,
                    "wrong": 0,
                    "accuracy_percentage": 0.0,
                    "accuracy_text": "0/0"
                }
            
            correct = sum(1 for attempt in attempts if attempt.is_correct)
            wrong = total - correct
            accuracy = (correct / total * 100) if total > 0 else 0
            
            return {
                "total_attempts": total,
                "correct": correct,
                "wrong": wrong,
                "accuracy_percentage": accuracy,
                "accuracy_text": f"{correct}/{total}"
            }
            
        except Exception as e:
            logger.error(f"Error getting overall stats: {e}")
            raise

    async def get_topic_wise_stats(self, user_id: int) -> dict[str, dict[str, any]]:
        """
        Get statistics broken down by topic.
        
        Args:
            user_id: User ID
            
        Returns:
            Dictionary with topic-wise statistics
            Format: {topic: {total, correct, accuracy_percentage}}
        """
        try:
            attempts = await self.db_client.get_quiz_attempts(user_id)
            
            topic_stats: dict[str, dict[str, any]] = defaultdict(
                lambda: {"total": 0, "correct": 0}
            )
            
            for attempt in attempts:
                topic = attempt.topic
                topic_stats[topic]["total"] += 1
                if attempt.is_correct:
                    topic_stats[topic]["correct"] += 1
            
            # Calculate accuracy percentages
            result = {}
            for topic, stats in topic_stats.items():
                total = stats["total"]
                correct = stats["correct"]
                accuracy = (correct / total * 100) if total > 0 else 0
                result[topic] = {
                    "total": total,
                    "correct": correct,
                    "accuracy_percentage": accuracy
                }
            
            return result
            
        except Exception as e:
            logger.error(f"Error getting topic-wise stats: {e}")
            raise

    async def get_weak_topics(self, user_id: int, limit: int = 3) -> list[tuple[str, float]]:
        """
        Get the weakest topics for a user.
        
        Args:
            user_id: User ID
            limit: Number of weak topics to return (default 3)
            
        Returns:
            List of tuples (topic, accuracy_percentage) sorted by accuracy (lowest first)
        """
        try:
            topic_stats = await self.get_topic_wise_stats(user_id)
            
            if not topic_stats:
                return []
            
            # Sort by accuracy (lowest first)
            sorted_topics = sorted(
                topic_stats.items(),
                key=lambda x: x[1]["accuracy_percentage"]
            )
            
            result = [(topic, stats["accuracy_percentage"]) for topic, stats in sorted_topics[:limit]]
            return result
            
        except Exception as e:
            logger.error(f"Error getting weak topics: {e}")
            raise

    async def get_current_affairs_stats(self, user_id: int) -> dict[str, any]:
        """
        Get current affairs statistics for a user.
        
        Args:
            user_id: User ID
            
        Returns:
            Dictionary with current affairs statistics
        """
        try:
            attempts = await self.db_client.get_current_affairs_attempts(user_id)
            
            total = len(attempts)
            if total == 0:
                return {
                    "total_attempts": 0,
                    "correct": 0,
                    "wrong": 0,
                    "accuracy_percentage": 0.0,
                    "accuracy_text": "0/0"
                }
            
            correct = sum(1 for attempt in attempts if attempt.is_correct)
            wrong = total - correct
            accuracy = (correct / total * 100) if total > 0 else 0
            
            return {
                "total_attempts": total,
                "correct": correct,
                "wrong": wrong,
                "accuracy_percentage": accuracy,
                "accuracy_text": f"{correct}/{total}"
            }
            
        except Exception as e:
            logger.error(f"Error getting current affairs stats: {e}")
            raise

    async def get_streak(self, user_id: int) -> int:
        """
        Get current streak count for a user.
        
        Args:
            user_id: User ID
            
        Returns:
            Number of consecutive days with at least one attempt
        """
        try:
            streak = await self.db_client.get_streak_count(user_id)
            return streak
            
        except Exception as e:
            logger.error(f"Error getting streak: {e}")
            raise
