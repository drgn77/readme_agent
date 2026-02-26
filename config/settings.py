import os
from dotenv import load_dotenv

load_dotenv()

DISCORD_TOKEN = os.getenv("DISCORD_TOKEN")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")

if not DISCORD_TOKEN:
    raise ValueError("Missing DISCORD_TOKEN in .env file")

if not OPENAI_API_KEY:
    raise ValueError("Missing OPENAI_API_KEY in .env file")

if not GITHUB_TOKEN:
    raise ValueError("Missing GITHUB_TOKEN in .env file")