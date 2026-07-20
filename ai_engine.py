"""
ai_engine.py
------------
The "AI" layer of the platform.

Design goal: the platform must run out-of-the-box with NO API key
(local rule-based engine), but every function here is written so that
swapping in a real LLM (OpenAI / Hugging Face) only requires editing
the marked sections -- the rest of the app (routes, templates) never
needs to change because it only talks to this module's public
functions.

Public functions used elsewhere in the app:
    - evaluate_answer(question, answer) -> dict
    - generate_feedback(scores, question, answer) -> str
    - detect_weak_topics(user_id) -> list[str]
    - recommend_difficulty(user_id, category) -> str
    - predict_interview_score(user_id) -> float
    - generate_resume_questions(resume_text) -> list[str]
"""

import re
import random
from collections import defaultdict

# A small stopword list used for keyword / relevance extraction.
STOPWORDS = set("""
a an the is are was were be been being of to in on for with and or but if then
so that this these those i you he she it we they my your his her its our their
as at by from not no do does did have has had can could should would will shall
""".split())

FILLER_WORDS = {"um", "uh", "like", "actually", "basically", "literally", "you know", "kind of", "sort of"}

# Very small grammar heuristics: common issues to flag without a full NLP model.
COMMON_GRAMMAR_ISSUES = [
    (r"\bi is\b", "Use 'I am' instead of 'I is'."),
    (r"\bhe don't\b|\bshe don't\b", "Use 'doesn't' with he/she."),
    (r"\bmore better\b", "Avoid double comparatives, use 'better'."),
    (r"\bcan able to\b", "Use 'can' or 'able to', not both."),
    (r"\bi has\b", "Use 'I have' instead of 'I has'."),
]


def _tokenize(text):
    return re.findall(r"[a-zA-Z]+", (text or "").lower())


def _keywords(text):
    return [w for w in _tokenize(text) if w not in STOPWORDS and len(w) > 2]


# ---------------------------------------------------------------------------
# 1. QUESTION GENERATION
# ---------------------------------------------------------------------------
def pick_questions(all_questions, category, difficulty, count=5):
    """
    Randomly select `count` questions matching category/difficulty.
    Falls back gracefully if not enough questions exist at that difficulty.
    ---
    To use a real LLM instead: replace this with a call that PROMPTS the
    model, e.g.:
        prompt = f"Generate {count} {difficulty} {category} interview questions."
        response = openai_client.chat.completions.create(...)
    and parse the returned list. Keep the same return shape (list of Question
    objects) so templates keep working.
    """
    pool = [q for q in all_questions if q.category == category and q.difficulty == difficulty]
    if len(pool) < count:
        backup = [q for q in all_questions if q.category == category and q not in pool]
        random.shuffle(backup)
        pool = pool + backup
    random.shuffle(pool)
    return pool[:count]


def generate_resume_questions(resume_text):
    """
    Very lightweight 'resume-based question generation': scans resume text
    for tech keywords and returns tailored questions. Swap with an LLM call
    for higher quality in production.
    """
    tech_map = {
        "python": "Explain how Python's garbage collection works.",
        "java": "What is the difference between JVM, JRE, and JDK?",
        "react": "Explain the Virtual DOM and why React uses it.",
        "flask": "How does Flask handle routing internally?",
        "django": "Explain Django's MVT architecture.",
        "sql": "What is the difference between a JOIN and a subquery?",
        "machine learning": "Explain the bias-variance tradeoff.",
        "data structures": "Compare an array and a linked list in terms of time complexity.",
        "dsa": "Explain how a hash map achieves O(1) average lookup.",
        "cloud": "What is the difference between IaaS, PaaS, and SaaS?",
        "aws": "Explain the difference between EC2 and Lambda.",
        "node": "Explain the Node.js event loop.",
        "os": "Explain the difference between a process and a thread.",
        "dbms": "Explain ACID properties in a database transaction.",
        "networking": "Explain the difference between TCP and UDP.",
    }
    text_lower = (resume_text or "").lower()
    generated = [q for kw, q in tech_map.items() if kw in text_lower]
    if not generated:
        generated = [
            "Walk me through a project mentioned in your resume.",
            "What was the most challenging bug you fixed recently?",
        ]
    return generated[:8]


# ---------------------------------------------------------------------------
# 2. ANSWER EVALUATION
# ---------------------------------------------------------------------------
def evaluate_answer(question_text, answer_text, ideal_keywords=None):
    """
    Scores an answer across 4 dimensions (0-100 each) and an overall score.

    grammar_score      -> heuristic sentence/structure check
    relevance_score    -> keyword overlap between question+ideal_keywords and answer
    technical_score    -> presence of domain keywords, structure, specificity
    confidence_score   -> answer length, filler-word ratio, hedging language

    ---
    To use a real LLM: replace the body with a prompt like:
        "Evaluate this interview answer for grammar, relevance, technical
        accuracy and confidence on a 0-100 scale each. Question: ...
        Answer: ... Return JSON."
    and parse the JSON response into the same dict shape.
    """
    answer_text = (answer_text or "").strip()

    if not answer_text:
        return {
            "grammar_score": 0, "relevance_score": 0,
            "technical_score": 0, "confidence_score": 0, "overall": 0,
        }

    words = answer_text.split()
    word_count = len(words)

    # ---- Grammar heuristic ----
    grammar_score = 90
    for pattern, _ in COMMON_GRAMMAR_ISSUES:
        if re.search(pattern, answer_text.lower()):
            grammar_score -= 15
    sentences = re.split(r"[.!?]", answer_text)
    sentences = [s.strip() for s in sentences if s.strip()]
    if sentences:
        capitalized = sum(1 for s in sentences if s[:1].isupper())
        grammar_score -= (len(sentences) - capitalized) * 3
    grammar_score = max(0, min(100, grammar_score))

    # ---- Relevance heuristic ----
    q_keywords = set(_keywords(question_text))
    if ideal_keywords:
        q_keywords |= {k.strip().lower() for k in ideal_keywords.split(",") if k.strip()}
    a_keywords = set(_keywords(answer_text))
    if q_keywords:
        overlap = len(q_keywords & a_keywords)
        relevance_score = min(100, int((overlap / max(1, len(q_keywords))) * 100) + 20)
    else:
        relevance_score = 60
    relevance_score = max(0, min(100, relevance_score))

    # ---- Technical accuracy heuristic ----
    technical_terms_found = len(a_keywords & q_keywords)
    specificity_bonus = 10 if any(ch.isdigit() for ch in answer_text) else 0
    technical_score = min(100, 40 + technical_terms_found * 8 + specificity_bonus)
    if word_count < 15:
        technical_score = int(technical_score * 0.6)
    technical_score = max(0, min(100, technical_score))

    # ---- Confidence heuristic ----
    filler_hits = sum(answer_text.lower().count(f) for f in FILLER_WORDS)
    hedging = len(re.findall(r"\b(maybe|i think|not sure|probably|i guess)\b", answer_text.lower()))
    length_score = min(60, word_count)
    confidence_score = length_score + 40 - (filler_hits * 8) - (hedging * 6)
    confidence_score = max(0, min(100, confidence_score))

    overall = round(
        grammar_score * 0.2 + relevance_score * 0.3 + technical_score * 0.35 + confidence_score * 0.15, 1
    )

    return {
        "grammar_score": grammar_score,
        "relevance_score": relevance_score,
        "technical_score": technical_score,
        "confidence_score": confidence_score,
        "overall": overall,
    }


def generate_feedback(scores, question_text, answer_text):
    """Turns numeric scores into human-readable improvement suggestions."""
    tips = []

    if scores["grammar_score"] < 70:
        tips.append("Watch your sentence structure and grammar — read your answer aloud before submitting.")
    if scores["relevance_score"] < 60:
        tips.append("Try to address the question more directly; include terms and concepts it specifically asks about.")
    if scores["technical_score"] < 60:
        tips.append("Add more technical depth: mention specific concepts, examples, or a mini walkthrough.")
    if scores["confidence_score"] < 60:
        tips.append("Avoid filler words ('um', 'like') and hedging phrases ('I think', 'maybe') — state your answer with conviction.")
    if not (answer_text or "").strip():
        tips.append("You didn't provide an answer — try to attempt every question, even partially.")

    if not tips:
        tips.append("Strong answer! Well-structured, relevant, and confident. Keep it up.")

    verdict = "Excellent" if scores["overall"] >= 80 else \
              "Good" if scores["overall"] >= 60 else \
              "Needs Improvement" if scores["overall"] >= 40 else "Weak"

    return f"Verdict: {verdict} ({scores['overall']}/100). " + " ".join(tips)


# ---------------------------------------------------------------------------
# 3. PROGRESS INTELLIGENCE
# ---------------------------------------------------------------------------
def detect_weak_topics(answers_with_questions, threshold=60):
    """
    answers_with_questions: list of (Answer, Question) tuples.
    Returns topics/categories where the average score is below threshold.
    """
    topic_scores = defaultdict(list)
    for ans, q in answers_with_questions:
        key = q.topic or q.category
        topic_scores[key].append(ans.score or 0)

    weak = []
    for topic, scores in topic_scores.items():
        avg = sum(scores) / len(scores)
        if avg < threshold:
            weak.append((topic, round(avg, 1)))
    weak.sort(key=lambda x: x[1])
    return weak


def detect_strong_topics(answers_with_questions, threshold=75):
    topic_scores = defaultdict(list)
    for ans, q in answers_with_questions:
        key = q.topic or q.category
        topic_scores[key].append(ans.score or 0)

    strong = []
    for topic, scores in topic_scores.items():
        avg = sum(scores) / len(scores)
        if avg >= threshold:
            strong.append((topic, round(avg, 1)))
    strong.sort(key=lambda x: -x[1])
    return strong


def recommend_difficulty(recent_scores):
    """Simple adaptive-difficulty logic based on recent session scores."""
    if not recent_scores:
        return "Easy"
    avg = sum(recent_scores) / len(recent_scores)
    if avg >= 80:
        return "Hard"
    elif avg >= 55:
        return "Medium"
    return "Easy"


def predict_interview_score(session_scores):
    """
    Naive 'prediction': weighted average that favors recent sessions
    (simple exponential weighting) to project the next likely score.
    """
    if not session_scores:
        return 0.0
    weights = [1.2 ** i for i in range(len(session_scores))]
    weighted_sum = sum(s * w for s, w in zip(session_scores, weights))
    return round(weighted_sum / sum(weights), 1)
