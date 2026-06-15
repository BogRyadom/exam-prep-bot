"""
AI client for Anthropic Claude API interactions.
Handles quiz generation, current affairs, and vision-based doubt solving.
"""

import asyncio
import json
import logging
import os
import urllib.error
import urllib.request
from typing import Any
import base64

from anthropic import Anthropic

logger = logging.getLogger(__name__)


class AIClient:
    """Client for Anthropic Claude API or Groq API."""

    def __init__(
        self,
        api_key: str | None = None,
        groq_api_key: str | None = None,
        groq_model: str | None = None,
        groq_host: str | None = None
    ):
        """
        Initialize the AI client.

        Args:
            api_key: Anthropic API key from environment variables
            groq_api_key: Groq API key for remote inference
            groq_model: Groq model name
            groq_host: Optional Groq API base URL
        """
        self.api_key = api_key
        self.groq_api_key = groq_api_key or os.getenv("GROQ_API_KEY")
        self.groq_model = groq_model or os.getenv("GROQ_MODEL") or "llama-3.1-8b-instant"
        self.groq_host = groq_host or os.getenv("GROQ_HOST") or "https://api.groq.com/openai/v1"
        self.use_groq = bool(self.groq_api_key)

        if self.use_groq:
            logger.info(f"Using Groq API model: {self.groq_model}")
        else:
            if not api_key:
                raise ValueError("Missing Anthropic API key or Groq API key")
            self.client = Anthropic(api_key=api_key)
            self.model = "claude-sonnet-4-20250514"

    async def _run_groq(self, prompt: str) -> str:
        import httpx
        url = f"{self.groq_host.rstrip('/')}/chat/completions"
        headers = {
             "Authorization": f"Bearer {self.groq_api_key}",
             "Content-Type": "application/json"
        }
        payload = {
            "model": self.groq_model,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0
        }
        async with httpx.AsyncClient(timeout=60.0) as client:
             response = await client.post(url, headers=headers, json=payload)
             if response.status_code != 200:
                raise RuntimeError(f"Groq API request failed: {response.status_code} {response.text}")
             result = response.json()
             return result["choices"][0]["message"]["content"].strip()
 
    async def generate_quiz(self, exam_type: str, topics: list[str]) -> dict[str, Any]:
        """
        Generate 10 quiz questions using Claude or Groq.
        
        Args:
            exam_type: SSC, IBPS, or RRB
            topics: List of topics to cover
            
        Returns:
            Dictionary with key "questions" containing list of question objects
            Each question has: question, options, correct, explanation, topic, subtopic
        """
        try:
            from .prompts import QUIZ_GENERATION_PROMPT, QUIZ_TOPICS_MAP

            topics_str = ", ".join(QUIZ_TOPICS_MAP.get(exam_type, topics))
            prompt = QUIZ_GENERATION_PROMPT.format(
                exam_type=exam_type,
                topics=topics_str
            )

            if self.use_groq:
                response_text = await self._run_groq(prompt)
            else:
                message = self.client.messages.create(
                    model=self.model,
                    max_tokens=4000,
                    messages=[{"role": "user", "content": prompt}]
                )
                response_text = message.content[0].text.strip()

        #    if response_text.startswith("```"):
        #       response_text = response_text.split("```")[1]
        #        if response_text.startswith("json"):
        #            response_text = response_text[4:]
        #        response_text = response_text.strip()
        #    if response_text.endswith("```"):
        #        response_text = response_text.rsplit("```", 1)[0].strip()

            start = response_text.find("[")
            end = response_text.rfind("]")
            if start != -1 and end != -1:
                response_text = response_text[start:end+1]

            questions = json.loads(response_text)
            logger.info(f"Generated {len(questions)} quiz questions for {exam_type}")
            return {"questions": questions}

        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse quiz JSON: {e}")
            raise ValueError("Invalid response format from model")
        except Exception as e:
            logger.error(f"Error generating quiz: {e}")
            raise

    async def generate_current_affairs(self) -> dict[str, Any]:
        """
        Generate 5 current affairs MCQ questions.
        
        Returns:
            Dictionary with key "questions" containing list of question objects
            Each question has: question, options, correct, explanation, topic
        """
        try:
            from .prompts import CURRENT_AFFAIRS_PROMPT

            if self.use_groq:
                response_text = await self._run_groq(CURRENT_AFFAIRS_PROMPT)
            else:
                message = self.client.messages.create(
                    model=self.model,
                    max_tokens=2000,
                    messages=[{"role": "user", "content": CURRENT_AFFAIRS_PROMPT}]
                )
                response_text = message.content[0].text.strip()

           # if response_text.startswith("```"):
            #    response_text = response_text.split("```")[1]
             #   if response_text.startswith("json"):
              #      response_text = response_text[4:]
               # response_text = response_text.strip()
           # if response_text.endswith("```"):
            #    response_text = response_text.rsplit("```", 1)[0].strip()

            start = response_text.find("[")
            end = response_text.rfind("]")
            if start != -1 and end != -1:
                response_text = response_text[start:end+1]

            questions = json.loads(response_text)
            logger.info(f"Generated {len(questions)} current affairs questions")
            return {"questions": questions}

        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse current affairs JSON: {e}")
            raise ValueError("Invalid response format from model")
        except Exception as e:
            logger.error(f"Error generating current affairs: {e}")
            raise

    async def solve_doubt_with_image(self, image_base64: str, mime_type: str) -> str:
        """
        Solve a doubt using an image.
        """
        if self.use_groq:
            raise NotImplementedError(
                "❌ Local Groq image solving is not supported. Use text doubts or switch to Anthropic."
            )

        try:
            from .prompts import DOUBT_SOLVING_PROMPT

            message = self.client.messages.create(
                model=self.model,
                max_tokens=2000,
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "image",
                                "source": {
                                    "type": "base64",
                                    "media_type": mime_type,
                                    "data": image_base64,
                                },
                            },
                            {
                                "type": "text",
                                "text": DOUBT_SOLVING_PROMPT
                            }
                        ],
                    }
                ],
            )

            solution = message.content[0].text
            logger.info("Doubt solved successfully with image")
            return solution

        except Exception as e:
            logger.error(f"Error solving doubt with image: {e}")
            raise

    async def solve_doubt_with_text(self, question_text: str) -> str:
        """
        Solve a doubt using just text.
        
        Args:
            question_text: The question/doubt text
            
        Returns:
            The solution text from Claude or Groq
        """
        try:
            from .prompts import DOUBT_SOLVING_PROMPT

            if self.use_groq:
                response_text = await self._run_groq(
                    f"{DOUBT_SOLVING_PROMPT}\n\nQuestion: {question_text}"
                )
                return response_text

            message = self.client.messages.create(
                model=self.model,
                max_tokens=2000,
                messages=[
                    {
                        "role": "user",
                        "content": f"{DOUBT_SOLVING_PROMPT}\n\nQuestion: {question_text}"
                    }
                ],
            )

            solution = message.content[0].text
            logger.info("Doubt solved successfully with text")
            return solution

        except Exception as e:
            logger.error(f"Error solving doubt with text: {e}")
            raise
