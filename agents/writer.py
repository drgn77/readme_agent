import asyncio
import logging
from pathlib import Path

from openai import AsyncOpenAI
from schemas.models import RepoAnalysis
from config.settings import OPENAI_API_KEY

logger = logging.getLogger(__name__)

PROMPTS_DIR = Path(__file__).parent.parent / "prompts"


class WriterAgent:
    def __init__(self):
        self.client = AsyncOpenAI(api_key=OPENAI_API_KEY)
        self.system_prompt = (PROMPTS_DIR / "writer_prompt.txt").read_text(encoding="utf-8")

    async def generate(self, analysis: RepoAnalysis) -> str:
        user_message = analysis.model_dump_json(indent=2)
        response = await self.client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": self.system_prompt},
                {"role": "user", "content": user_message}
            ],
            temperature=0.3
        )
        return response.choices[0].message.content
