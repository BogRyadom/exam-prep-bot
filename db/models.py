"""
Database models and data classes for the application.
"""

from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class User:
    """User database model."""
    id: int
    telegram_id: int
    username: Optional[str]
    exam_type: str
    created_at: datetime


@dataclass
class QuizAttempt:
    """Quiz attempt record."""
    id: int
    user_id: int
    question_text: str
    topic: str
    subtopic: Optional[str]
    user_answer: Optional[str]
    correct_answer: str
    is_correct: bool
    timestamp: datetime


@dataclass
class CurrentAffairsAttempt:
    """Current affairs attempt record."""
    id: int
    user_id: int
    question_text: str
    topic: str
    user_answer: Optional[str]
    correct_answer: str
    is_correct: bool
    timestamp: datetime


@dataclass
class DailyStreak:
    """Daily streak record."""
    id: int
    user_id: int
    date: str
    attempted: bool
