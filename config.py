import os
from dotenv import load_dotenv

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_MODEL = "llama-3.3-70b-versatile"

DATABASE_PATH = os.path.join(os.path.dirname(__file__), "provenance_guard.db")

LLM_WEIGHT = 0.55
STYLOMETRIC_WEIGHT = 0.45
DISAGREEMENT_THRESHOLD = 0.3
FALSE_POSITIVE_BIAS = 0.05

AI_THRESHOLD = 0.72
HUMAN_THRESHOLD = 0.38

RATE_LIMIT_SUBMIT = "10 per minute;100 per day"
