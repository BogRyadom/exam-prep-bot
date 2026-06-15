"""
Quiz engine: generates quizzes, validates answers, and tracks attempts.
Uses AI client for generation and database client for persistence.
"""

import logging
from typing import Optional, Any

from .ai_client import AIClient
from .prompts import QUIZ_TOPICS_MAP

logger = logging.getLogger(__name__)


class QuizEngine:
    """Engine for quiz generation and management."""

    def __init__(self, ai_client: AIClient):
        """
        Initialize quiz engine.
        
        Args:
            ai_client: AIClient instance for Claude API calls
        """
        self.ai_client = ai_client

    async def generate_quiz(self, exam_type: str) -> dict[str, Any]:
        """
        Generate a new quiz for the user's exam type.
        
        Args:
            exam_type: The user's exam type (SSC, IBPS, or RRB)
            
        Returns:
            Dictionary with "questions" list containing quiz questions
            Each question has: question, options, correct, explanation, topic, subtopic
        """
        try:
            topics = QUIZ_TOPICS_MAP.get(exam_type, ["Quantitative Aptitude", "Reasoning", "English", "General Awareness"])
            
            result = await self.ai_client.generate_quiz(exam_type, topics)
            logger.info(f"Quiz generated for exam type: {exam_type}")
            return result
            
        except Exception as e:
            logger.error(f"Error generating quiz: {e}")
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

    def get_explanation(self, question_data: dict[str, Any]) -> str:
        """
        Get explanation for a question.
        
        Args:
            question_data: The question object from generated quiz
            
        Returns:
            The explanation string
        """
        return question_data.get("explanation", "No explanation available")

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
            "topic": question_data.get("topic", ""),
            "subtopic": question_data.get("subtopic", "")
        }
