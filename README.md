# ✈️ AI-Driven Adaptive Quiz System — EASA Flight Dispatcher

An AI-powered adaptive quiz platform testing **Flight Dispatcher** knowledge under the **EASA framework**, covering **Navigation** and **Meteorology** topics across 10 progressive difficulty levels.

## Features

- **10 Adaptive Levels** — difficulty scales from basic terminology to expert-level operational scenarios
- **AI-Powered** — uses Google Gemini AI for dynamic question generation and contextual feedback (with offline fallback)
- **Instant Feedback** — immediate evaluation with explanations after each answer
- **Adaptive Progression** — correct answer → advance level; incorrect → retry at same level
- **Final Assessment** — score, rating, topic breakdown, and full question review
- **Modern UI** — dark aviation-themed design with glassmorphism and animations

## Tech Stack

- **Backend**: Python 3 + Flask
- **AI Engine**: Google Gemini (via `google-generativeai` SDK)
- **Frontend**: HTML5, CSS3, Vanilla JavaScript
- **Question Bank**: 100 curated EASA questions (fallback when no API key)

## Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. (Optional) Configure AI
Copy `.env.example` to `.env` and add your free Gemini API key from [aistudio.google.com](https://aistudio.google.com):
```bash
cp .env.example .env
# Edit .env and set GEMINI_API_KEY=your_key
```
> The quiz works fully without an API key using the built-in 100-question bank.

### 3. Run the Application
```bash
python app.py
```
Open **http://127.0.0.1:5000** in your browser.

## Project Structure

```
├── app.py              # Flask application & routes
├── config.py           # Configuration (API keys, quiz settings)
├── quiz_engine.py      # Adaptive quiz logic & session management
├── ai_service.py       # Google Gemini AI integration + fallback
├── question_bank.py    # 100 curated EASA questions (10 levels)
├── requirements.txt    # Python dependencies
├── .env.example        # Environment variable template
├── templates/
│   ├── base.html       # Base layout
│   ├── index.html      # Landing page
│   ├── quiz.html       # Quiz interface
│   └── results.html    # Final results
└── static/
    ├── css/style.css   # Styling
    └── js/quiz.js      # Client-side quiz logic
```

## How the Adaptive System Works

1. User starts at **Level 1**
2. Each question matches the current level's difficulty
3. **Correct** → advance to the next level (max Level 10)
4. **Incorrect** → stay at the current level
5. After **10 questions**, the user receives a final level rating based on performance

## Topics Covered

| Category | Topics |
|----------|--------|
| **Navigation** | VOR, DME, ILS, NDB, RNAV, PBN, RNP, ETOPS/EDTO, SID/STAR, flight planning, fuel planning, MEL, NOTAM, oceanic ops |
| **Meteorology** | METAR, TAF, SIGMET, fronts, thunderstorms, icing, jet streams, wind shear, microbursts, volcanic ash, CAT, density altitude |
