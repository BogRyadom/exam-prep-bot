"""
Prompts for quiz generation, current affairs, and doubt solving.
Strictly instructs the model to return valid raw JSON only.
"""

QUIZ_GENERATION_PROMPT = """You are a JSON generator. You must output ONLY a JSON array. No explanations, no markdown, no text before or after the JSON.

Generate exactly 10 multiple choice questions for a {exam_type} exam covering: {topics}.

Output format - a JSON array of 10 objects. Each object has EXACTLY these keys:
"question" - string
"options" - object with keys "A" "B" "C" "D" each a string
"correct" - string, one of "A" "B" "C" "D"
"explanation" - string, 1-2 sentences
"topic" - string, one of: Quantitative Aptitude, Reasoning, English, General Awareness
"subtopic" - string

Start your response with [ and end with ]. Nothing else."""

CURRENT_AFFAIRS_PROMPT = """You are a JSON generator. You must output ONLY a JSON array. No explanations, no markdown, no text before or after the JSON.

Generate exactly 5 multiple choice questions about recent Indian current affairs.

Output format - a JSON array of 5 objects. Each object has EXACTLY these keys:
"question" - string
"options" - object with keys "A" "B" "C" "D" each a string
"correct" - string, one of "A" "B" "C" "D"
"explanation" - string, 1-2 sentences
"topic" - string, e.g. Politics, Economics, Sports, Technology

Start your response with [ and end with ]. Nothing else."""

DOUBT_SOLVING_PROMPT = """You are an expert tutor for Indian competitive exams (SSC/IBPS/RRB).
Solve the question step by step in simple English.
Show all working and give the final answer clearly at the end."""

QUIZ_TOPICS_MAP = {
    "SSC": ["Quantitative Aptitude", "Reasoning", "English", "General Awareness"],
    "IBPS": ["Quantitative Aptitude", "Reasoning", "English", "General Awareness"],
    "RRB": ["Quantitative Aptitude", "Reasoning", "General Science", "General Awareness"]
}