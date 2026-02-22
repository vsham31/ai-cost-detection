import os
from dotenv import load_dotenv

load_dotenv()

# Database
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://postgres:postgres@localhost:5432/ai_cost_detection"
)

REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379")

# API Keys
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "")
COHERE_API_KEY = os.getenv("COHERE_API_KEY", "")

# App Config
APP_ENV = os.getenv("APP_ENV", "development")
SECRET_KEY = os.getenv("SECRET_KEY", "your-secret-key-change-in-production")
DEBUG = APP_ENV == "development"

# Rate Cards (as of 2024-2025)
LLM_RATE_CARDS = {
    "openai": {
        "gpt-4o": {
            "input": 2.50,  # $2.50 per 1M input tokens
            "output": 10.00,  # $10.00 per 1M output tokens
            "vision_input": 0.01275,  # per image
        },
        "gpt-4-turbo": {
            "input": 10.00,
            "output": 30.00,
        },
        "gpt-3.5-turbo": {
            "input": 0.50,
            "output": 1.50,
        },
    },
    "anthropic": {
        "claude-3-opus": {
            "input": 15.00,  # per 1M tokens
            "output": 75.00,
        },
        "claude-3-sonnet": {
            "input": 3.00,
            "output": 15.00,
        },
        "claude-3-haiku": {
            "input": 0.80,
            "output": 4.00,
        },
    },
    "google": {
        "gemini-1.5-pro": {
            "input": 1.25,
            "output": 5.00,
        },
        "gemini-1.5-flash": {
            "input": 0.075,
            "output": 0.30,
        },
        "gemini-pro": {
            "input": 0.00050,
            "output": 0.0015,
        },
    },
    "cohere": {
        "command": {
            "input": 0.50,
            "output": 1.50,
        },
    },
}

# INR Conversion (approximate, as of Feb 2025)
USD_TO_INR = 83.50

print(f"[Config] Environment: {APP_ENV}")
print(f"[Config] Database: {DATABASE_URL[:30]}...")
print(f"[Config] Redis: {REDIS_URL}")
