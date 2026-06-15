"""
Current affairs module: generates and manages current affairs questions.
"""

import logging
from typing import Any

from .ai_client import AIClient

logger = logging.getLogger(__name__)


class CurrentAffairsEngine:
    """Engine for current affairs question generation and management."""

    def __init__(self, ai_client: AIClient):
        """
        Initialize current affairs engine.
        
        Args:
            ai_client: AIClient instance for Claude API calls
        """
        self.ai_client = ai_client

    async def generate_current_affairs_quiz(self) -> dict[str, Any]:
        """
        Generate a new current affairs quiz with 5 questions.
        
        Returns:
            Dictionary with "questions" list containing current affairs questions
            Each question has: question, options, correct, explanation, topic
        """
        try:
            result = await self.ai_client.generate_current_affairs()
            logger.info("Current affairs quiz generated")
            return result
            
        except Exception as e:
            logger.error(f"Error generating current affairs quiz: {e}")
            raise

    def validate_answer(self, user_answer: str, correct_answer: str) -> bool:
        """
        Validate if user's answer is correct.
        
        Args:
            user_answer: The answer chosen by user (A, B, C, D)
            correct_answer: The correct answer (A, B, C, D)
            
        Returns:
            True if answer is correct, False otherwise
        """
        return user_answer.upper() == correct_answer.upper()

    def get_question_details(self, question_data: dict[str, Any]) -> dict[str, Any]:
        """
        Get detailed information about a question.
        
        Args:
            question_data: The question object
            
        Returns:
            Dictionary with question details
        """
        return {
            "question": question_data.get("question", ""),
            "options": question_data.get("options", {}),
            "correct": question_data.get("correct", ""),
            "explanation": question_data.get("explanation", ""),
            "topic": question_data.get("topic", "")
        }
