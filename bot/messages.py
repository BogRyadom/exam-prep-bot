"""
Bot messages: all user-facing strings as constants to avoid hardcoding.
"""

# Onboarding messages
START_MESSAGE = "🎯 Welcome to Exam Prep Bot!\n\nI help you prepare for exams with:\n✅ Daily quizzes\n📸 Photo doubt solving\n📰 Current affairs\n📊 Detailed stats\n\nLet's get started! Which exam are you preparing for?"

EXAM_SELECTED_MESSAGE = "✅ Great! You're now set to prepare for {exam_type}.\n\nHere's what I can help you with:\n\n📚 /quiz - Take a 10-question quiz\n📸 /doubt or send me a photo - Get solutions\n📰 /currentaffairs - 5 current affairs questions\n📊 /stats - See your progress\n\nLet's start learning! 🚀"

# Quiz messages
QUIZ_INSTRUCTIONS = "🎯 Quiz Time!\n\nYou have 10 questions. Choose one option for each question.\n\nLet's begin:"

QUIZ_QUESTION = "Question {number}/10:\n\n{question}"

QUIZ_CORRECT = "✅ Correct! Great job!"

QUIZ_WRONG = "❌ Wrong! Don't worry, you'll get it next time."

EXPLANATION_TEXT = "\n\n📖 Explanation: {explanation}\n\nTopic: {topic} | Subtopic: {subtopic}"

QUIZ_SUMMARY = "🎯 Quiz Complete!\n\nYour Score: {score}/10\n\n{accuracy_breakdown}\n\nWeak Topics: {weak_topics}\n\nKeep practicing! 💪"

# Doubt solving messages
DOUBT_RECEIVING = "📸 Got your image! Analyzing the question... Please wait."

DOUBT_SOLUTION = "✅ Here's the step-by-step solution:\n\n{solution}"

DOUBT_ERROR = "❌ Hmm, I couldn't understand the question in the image. Make sure it's:\n✓ Clear and readable\n✓ A math or reasoning problem\n✓ Related to competitive exams\n\nTry again with a clearer image!"

DOUBT_INVALID_FILE = "❌ Please send a valid image (JPEG, PNG, etc.) or use /doubt followed by text."

# Current Affairs messages
CURRENT_AFFAIRS_INSTRUCTIONS = "📰 Current Affairs Quiz!\n\nLet's test your knowledge about recent events. 5 questions coming up!"

CURRENT_AFFAIRS_QUESTION = "Question {number}/5:\n\n{question}"

CURRENT_AFFAIRS_SUMMARY = "📰 Current Affairs Quiz Complete!\n\nYour Score: {score}/5\n\n{accuracy_breakdown}\n\nStay updated! 📡"

# Stats messages
STATS_HEADER = "📊 Your Progress Dashboard\n\n"

STATS_OVERALL = "📈 Overall Performance\nAccuracy: {accuracy}% ({accuracy_text})\nTotal Attempts: {total}\n"

STATS_QUIZ = "📚 Quiz Stats\nAccuracy: {accuracy}% ({accuracy_text})\n"

STATS_CURRENT_AFFAIRS = "📰 Current Affairs\nAccuracy: {accuracy}% ({accuracy_text})\n"

STATS_STREAK = "🔥 Streak: {streak} days\n"

STATS_WEAK_TOPICS = "⚠️ Weak Topics:\n{weak_topics}"

STATS_NO_DATA = "📊 No data yet! Start with /quiz or /currentaffairs to build your stats. 🚀"

# Error messages
ERROR_MESSAGE = "❌ Something went wrong: {error}\n\nPlease try again later or contact support."

ERROR_API = "❌ AI service is temporarily unavailable. Please try again in a moment."

ERROR_DATABASE = "❌ Database error. Please try again."

ERROR_QUIZ_GENERATION = "❌ Couldn't generate quiz. Please try again with /quiz."

ERROR_CURRENT_AFFAIRS = "❌ Couldn't generate current affairs questions. Please try again with /currentaffairs."

# Help message
HELP_MESSAGE = """
🆘 Help - Available Commands:

/start - Begin setup or restart
/quiz - Take a 10-question quiz
/doubt - Solve a doubt (include question text)
/currentaffairs - 5 current affairs questions
/stats - View your progress
/help - Show this message

💡 Tips:
• Take daily quizzes to improve your accuracy
• Send photos of confusing questions with /doubt
• Check your stats to identify weak areas
• Share with friends and compete!
"""

# Navigation messages
BACK_BUTTON = "« Back"
SKIP_BUTTON = "Skip"
NEXT_BUTTON = "Next »"
SUBMIT_BUTTON = "Submit"
