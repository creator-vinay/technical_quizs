"""
Flask Application — AI-Driven Adaptive Quiz System for EASA Flight Dispatchers.
"""
from flask import Flask, render_template, request, session, redirect, url_for, jsonify
from config import Config
from quiz_engine import QuizSession
from ai_service import AIService
import json

app = Flask(__name__)
app.secret_key = Config.SECRET_KEY

# Initialize AI Service (singleton)
ai_service = AIService()


@app.route("/")
def index():
    """Landing page."""
    return render_template("index.html", ai_enabled=ai_service.ai_enabled)


@app.route("/start", methods=["POST"])
def start_quiz():
    """Initialize a new quiz session."""
    quiz = QuizSession()
    session["quiz"] = quiz.to_dict()
    session["current_question"] = None
    return redirect(url_for("quiz_page"))


@app.route("/quiz")
def quiz_page():
    """Render the quiz page."""
    quiz_data = session.get("quiz")
    if not quiz_data:
        return redirect(url_for("index"))

    quiz = QuizSession.from_dict(quiz_data)

    if quiz.is_complete:
        return redirect(url_for("results"))

    # Get the next question if we don't have one stored
    if not session.get("current_question"):
        topic = quiz.get_next_topic()
        question = ai_service.get_question(
            level=quiz.current_level,
            topic=topic,
            used_ids=quiz.used_question_ids
        )
        session["current_question"] = question

    question = session["current_question"]

    return render_template("quiz.html",
                           question=question,
                           question_num=quiz.current_question_num + 1,
                           total_questions=quiz.total_questions,
                           current_level=quiz.current_level,
                           score=quiz.score,
                           ai_enabled=ai_service.ai_enabled)


@app.route("/submit", methods=["POST"])
def submit_answer():
    """Evaluate the submitted answer and return feedback."""
    quiz_data = session.get("quiz")
    question_data = session.get("current_question")

    if not quiz_data or not question_data:
        return jsonify({"error": "No active quiz session."}), 400

    quiz = QuizSession.from_dict(quiz_data)
    user_answer = request.json.get("answer", "").upper()

    if not user_answer or user_answer not in ["A", "B", "C", "D"]:
        return jsonify({"error": "Invalid answer."}), 400

    # Evaluate with AI service
    evaluation = ai_service.evaluate_answer(question_data, user_answer)

    # Record in quiz engine
    quiz.record_answer(question_data, user_answer, evaluation)

    # Update session
    session["quiz"] = quiz.to_dict()
    session["current_question"] = None  # Clear so next load gets new question

    return jsonify({
        "is_correct": evaluation["is_correct"],
        "correct_answer": evaluation["correct_answer"],
        "correct_text": evaluation["correct_text"],
        "explanation": evaluation["explanation"],
        "user_answer": user_answer,
        "new_level": quiz.current_level,
        "score": quiz.score,
        "is_complete": quiz.is_complete,
        "question_num": quiz.current_question_num,
        "total_questions": quiz.total_questions
    })


@app.route("/next")
def next_question():
    """Move to the next question."""
    return redirect(url_for("quiz_page"))


@app.route("/results")
def results():
    """Display final results."""
    quiz_data = session.get("quiz")
    if not quiz_data:
        return redirect(url_for("index"))

    quiz = QuizSession.from_dict(quiz_data)
    results_data = quiz.get_final_results()

    return render_template("results.html", results=results_data)


@app.route("/restart", methods=["POST"])
def restart():
    """Start a new quiz."""
    session.clear()
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(debug=True, port=5000)
