"""
AI Service — Google Gemini integration for question generation, evaluation, and feedback.
Falls back to the curated question bank when API key is absent.
"""
import json
import random
from config import Config
from question_bank import QUESTION_BANK

# Try to import Gemini
try:
    import google.generativeai as genai
    GEMINI_AVAILABLE = True
except ImportError:
    GEMINI_AVAILABLE = False


class AIService:
    def __init__(self):
        self.api_key = Config.GEMINI_API_KEY
        self.model = None
        self.ai_enabled = False

        if self.api_key and self.api_key != "your_gemini_api_key_here" and GEMINI_AVAILABLE:
            try:
                genai.configure(api_key=self.api_key)
                self.model = genai.GenerativeModel(Config.GEMINI_MODEL)
                # Quick test
                self.model.generate_content("Say OK")
                self.ai_enabled = True
                print("[AI Service] Gemini AI enabled successfully.")
            except Exception as e:
                print(f"[AI Service] Gemini init failed: {e}. Using fallback question bank.")
                self.ai_enabled = False
        else:
            print("[AI Service] No valid API key. Using fallback question bank.")

    def get_question(self, level, topic=None, used_ids=None):
        """Get a question for the given level. Uses AI if available, otherwise falls back to bank."""
        if used_ids is None:
            used_ids = set()

        if self.ai_enabled:
            try:
                return self._generate_ai_question(level, topic)
            except Exception as e:
                print(f"[AI Service] AI generation failed: {e}. Using fallback.")

        return self._get_bank_question(level, topic, used_ids)

    def evaluate_answer(self, question_data, user_answer):
        """Evaluate the user's answer. Uses AI for richer feedback if available."""
        is_correct = user_answer.upper() == question_data["correct"].upper()
        correct_option = question_data["correct"]
        correct_text = question_data["options"][correct_option]

        if self.ai_enabled and not is_correct:
            try:
                feedback = self._get_ai_feedback(question_data, user_answer)
                return {
                    "is_correct": is_correct,
                    "correct_answer": correct_option,
                    "correct_text": correct_text,
                    "explanation": feedback,
                    "user_answer": user_answer.upper()
                }
            except Exception:
                pass

        return {
            "is_correct": is_correct,
            "correct_answer": correct_option,
            "correct_text": correct_text,
            "explanation": question_data["explanation"],
            "user_answer": user_answer.upper()
        }

    def _generate_ai_question(self, level, topic=None):
        """Generate a question using Gemini AI."""
        if topic is None:
            topic = random.choice(Config.TOPICS)

        difficulty_desc = {
            1: "very basic terminology and definitions",
            2: "basic concepts and simple recall",
            3: "understanding of fundamental principles",
            4: "application of concepts to simple scenarios",
            5: "intermediate knowledge with moderate complexity",
            6: "advanced concepts requiring analysis",
            7: "complex scenarios requiring synthesis of knowledge",
            8: "expert-level multi-factor analysis",
            9: "advanced operational decision-making scenarios",
            10: "complex real-world emergency/critical scenarios"
        }

        prompt = f"""Generate exactly ONE multiple-choice question for an EASA Flight Dispatcher exam.

Topic: Aviation {topic}
Difficulty Level: {level}/10 — {difficulty_desc.get(level, 'expert level')}

Return ONLY valid JSON (no markdown, no explanation) in this exact format:
{{
    "topic": "{topic}",
    "question": "The question text here?",
    "options": {{"A": "option A text", "B": "option B text", "C": "option C text", "D": "option D text"}},
    "correct": "B",
    "explanation": "Brief explanation of why this is correct."
}}"""

        response = self.model.generate_content(prompt)
        text = response.text.strip()
        # Clean potential markdown wrappers
        if text.startswith("```"):
            text = text.split("\n", 1)[1]
            text = text.rsplit("```", 1)[0]
        data = json.loads(text)
        data["id"] = f"ai_{level}_{random.randint(1000,9999)}"
        return data

    def _get_ai_feedback(self, question_data, user_answer):
        """Get richer feedback from AI when answer is incorrect."""
        user_text = question_data["options"].get(user_answer.upper(), "Unknown")
        correct_text = question_data["options"][question_data["correct"]]

        prompt = f"""The student answered an EASA Flight Dispatcher quiz question incorrectly.

Question: {question_data['question']}
Student's answer: {user_answer.upper()}) {user_text}
Correct answer: {question_data['correct']}) {correct_text}

Provide a brief (2-3 sentences) explanation of why the correct answer is right and why the student's choice was wrong. Be encouraging."""

        response = self.model.generate_content(prompt)
        return response.text.strip()

    def _get_bank_question(self, level, topic=None, used_ids=None):
        """Get a question from the curated bank."""
        if used_ids is None:
            used_ids = set()

        # Clamp level to available range
        level = max(1, min(level, 10))
        questions = QUESTION_BANK.get(level, QUESTION_BANK[1])

        # Filter by topic if specified
        if topic:
            filtered = [q for q in questions if q["topic"] == topic and q["id"] not in used_ids]
        else:
            filtered = [q for q in questions if q["id"] not in used_ids]

        # If all questions at this level are used, allow repeats
        if not filtered:
            filtered = [q for q in questions if (not topic or q["topic"] == topic)]

        if not filtered:
            filtered = questions

        return random.choice(filtered)
