/**
 * Quiz interaction logic — handles answer selection, submission (AJAX), 
 * feedback display, and navigation.
 */

let selectedAnswer = null;
let isSubmitting = false;

function selectOption(answer) {
    if (isSubmitting) return;

    // Deselect previous
    document.querySelectorAll('.option-btn').forEach(btn => {
        btn.classList.remove('selected');
    });

    // Select new
    selectedAnswer = answer;
    const btn = document.getElementById('option-' + answer);
    btn.classList.add('selected');

    // Enable submit
    document.getElementById('submit-btn').disabled = false;
}

async function submitAnswer() {
    if (!selectedAnswer || isSubmitting) return;
    isSubmitting = true;

    const submitBtn = document.getElementById('submit-btn');
    submitBtn.textContent = 'Evaluating...';
    submitBtn.disabled = true;

    try {
        const response = await fetch('/submit', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ answer: selectedAnswer })
        });

        const data = await response.json();
        if (data.error) {
            alert(data.error);
            isSubmitting = false;
            submitBtn.textContent = 'Submit Answer';
            submitBtn.disabled = false;
            return;
        }

        // Reveal correct/incorrect on options
        revealAnswers(data);

        // Show feedback overlay after a short delay
        setTimeout(() => {
            showFeedback(data);
        }, 800);

    } catch (err) {
        console.error('Submit error:', err);
        alert('An error occurred. Please try again.');
        isSubmitting = false;
        submitBtn.textContent = 'Submit Answer';
        submitBtn.disabled = false;
    }
}

function revealAnswers(data) {
    // Disable all options
    document.querySelectorAll('.option-btn').forEach(btn => {
        btn.classList.add('disabled');
    });

    // Highlight correct answer
    const correctBtn = document.getElementById('option-' + data.correct_answer);
    if (correctBtn) {
        correctBtn.classList.remove('selected');
        correctBtn.classList.add('correct-reveal');
    }

    // Highlight user's incorrect answer
    if (!data.is_correct) {
        const userBtn = document.getElementById('option-' + data.user_answer);
        if (userBtn) {
            userBtn.classList.remove('selected');
            userBtn.classList.add('incorrect-reveal');
        }
    }
}

function showFeedback(data) {
    const overlay = document.getElementById('feedback-overlay');
    const card = document.getElementById('feedback-card');
    const icon = document.getElementById('feedback-icon');
    const title = document.getElementById('feedback-title');
    const answer = document.getElementById('feedback-answer');
    const explanation = document.getElementById('feedback-explanation');
    const levelChange = document.getElementById('feedback-level-change');
    const nextBtnText = document.getElementById('next-btn-text');

    if (data.is_correct) {
        card.className = 'feedback-card correct';
        icon.textContent = '✅';
        title.textContent = 'Correct!';
        answer.innerHTML = 'Answer: <strong>' + data.correct_answer + ') ' + data.correct_text + '</strong>';
        levelChange.textContent = '📈 Advancing to Level ' + data.new_level;
    } else {
        card.className = 'feedback-card incorrect';
        icon.textContent = '❌';
        title.textContent = 'Incorrect';
        answer.innerHTML = 'Correct answer: <strong>' + data.correct_answer + ') ' + data.correct_text + '</strong>';
        levelChange.textContent = '📋 Staying at Level ' + data.new_level;
    }

    explanation.textContent = data.explanation;

    if (data.is_complete) {
        nextBtnText.textContent = 'View Results';
    } else {
        nextBtnText.textContent = 'Next Question (' + data.question_num + '/' + data.total_questions + ')';
    }

    overlay.style.display = 'flex';
}

function nextQuestion() {
    window.location.href = '/quiz';
}

// Keyboard shortcuts
document.addEventListener('keydown', function(e) {
    if (isSubmitting && e.key !== 'Enter') return;

    const key = e.key.toUpperCase();
    if (['A', 'B', 'C', 'D'].includes(key)) {
        selectOption(key);
    } else if (e.key === 'Enter') {
        const overlay = document.getElementById('feedback-overlay');
        if (overlay && overlay.style.display === 'flex') {
            nextQuestion();
        } else if (selectedAnswer && !isSubmitting) {
            submitAnswer();
        }
    }
});
