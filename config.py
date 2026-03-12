"""
Configuration for the AI-Driven Adaptive Quiz System.
"""
import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "easa-quiz-secret-key-2024")
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")

    # Quiz settings
    TOTAL_QUESTIONS = 10
    TOTAL_LEVELS = 10
    TOPICS = ["Navigation", "Meteorology"]

    # AI Model
    GEMINI_MODEL = "gemini-2.0-flash"
