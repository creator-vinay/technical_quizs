"""
Quiz Engine — Core adaptive quiz logic managing sessions, level progression, and scoring.
"""
import random
from config import Config


class QuizSession:
    """Represents a single quiz session for one user."""

    def __init__(self):
        self.current_level = 1
        self.current_question_num = 0  # 0-indexed, 0 to 9
        self.score = 0
        self.highest_level_reached = 1
        self.history = []  # list of dicts with question, answer, result info
        self.used_question_ids = set()
        self.total_questions = Config.TOTAL_QUESTIONS
        self.is_complete = False
        self.current_question = None
        self.feedback = None
        self.topic_scores = {"Navigation": {"correct": 0, "total": 0},
                             "Meteorology": {"correct": 0, "total": 0}}

    def get_next_topic(self):
        """Alternate between topics for variety."""
        if self.current_question_num % 2 == 0:
            return "Navigation"
        return "Meteorology"

    def record_answer(self, question_data, user_answer, evaluation):
        """Record the answer and update session state."""
        is_correct = evaluation["is_correct"]
        topic = question_data.get("topic", "General")

        # Track topic performance
        if topic in self.topic_scores:
            self.topic_scores[topic]["total"] += 1
            if is_correct:
                self.topic_scores[topic]["correct"] += 1

        # Record to history
        self.history.append({
            "question_num": self.current_question_num + 1,
            "level": self.current_level,
            "topic": topic,
            "question": question_data["question"],
            "user_answer": user_answer.upper(),
            "correct_answer": question_data["correct"],
            "is_correct": is_correct,
            "explanation": evaluation["explanation"]
        })

        # Update score
        if is_correct:
            self.score += 1

        # Mark question as used
        if "id" in question_data:
            self.used_question_ids.add(question_data["id"])

        # Store feedback for display
        self.feedback = evaluation

        # Adaptive level progression
        if is_correct:
            # Advance to next level (cap at 10)
            self.current_level = min(self.current_level + 1, Config.TOTAL_LEVELS)
        # If incorrect, stay at current level (no regression)

        # Track highest level reached
        self.highest_level_reached = max(self.highest_level_reached, self.current_level)

        # Move to next question
        self.current_question_num += 1

        # Check if quiz is complete
        if self.current_question_num >= self.total_questions:
            self.is_complete = True

    def get_final_results(self):
        """Generate final results summary."""
        # Determine final assigned level based on performance
        percentage = (self.score / self.total_questions) * 100

        if percentage >= 90:
            final_level = 10
            rating = "Expert Flight Dispatcher"
            badge = "🏆"
        elif percentage >= 80:
            final_level = 8
            rating = "Senior Dispatcher"
            badge = "🥇"
        elif percentage >= 70:
            final_level = 7
            rating = "Advanced Dispatcher"
            badge = "🥈"
        elif percentage >= 60:
            final_level = 6
            rating = "Proficient Dispatcher"
            badge = "🥉"
        elif percentage >= 50:
            final_level = 5
            rating = "Intermediate Dispatcher"
            badge = "✈️"
        elif percentage >= 40:
            final_level = 4
            rating = "Junior Dispatcher"
            badge = "📋"
        elif percentage >= 30:
            final_level = 3
            rating = "Apprentice Dispatcher"
            badge = "📖"
        elif percentage >= 20:
            final_level = 2
            rating = "Trainee"
            badge = "🎓"
        else:
            final_level = 1
            rating = "Beginner"
            badge = "📚"

        return {
            "score": self.score,
            "total": self.total_questions,
            "percentage": percentage,
            "highest_level_reached": self.highest_level_reached,
            "final_level": final_level,
            "rating": rating,
            "badge": badge,
            "history": self.history,
            "topic_scores": self.topic_scores
        }

    def to_dict(self):
        """Serialize session to dict for Flask session storage."""
        return {
            "current_level": self.current_level,
            "current_question_num": self.current_question_num,
            "score": self.score,
            "highest_level_reached": self.highest_level_reached,
            "history": self.history,
            "used_question_ids": list(self.used_question_ids),
            "total_questions": self.total_questions,
            "is_complete": self.is_complete,
            "topic_scores": self.topic_scores,
        }

    @classmethod
    def from_dict(cls, data):
        """Deserialize session from dict."""
        session = cls()
        session.current_level = data.get("current_level", 1)
        session.current_question_num = data.get("current_question_num", 0)
        session.score = data.get("score", 0)
        session.highest_level_reached = data.get("highest_level_reached", 1)
        session.history = data.get("history", [])
        session.used_question_ids = set(data.get("used_question_ids", []))
        session.total_questions = data.get("total_questions", Config.TOTAL_QUESTIONS)
        session.is_complete = data.get("is_complete", False)
        session.topic_scores = data.get("topic_scores",
                                        {"Navigation": {"correct": 0, "total": 0},
                                         "Meteorology": {"correct": 0, "total": 0}})
        return session
