import json
import asyncio
import logging
from pathlib import Path

from openai import AsyncOpenAI
from schemas.models import RepoAnalysis, QAResult
from config.settings import OPENAI_API_KEY

logger = logging.getLogger(__name__)

PROMPTS_DIR = Path(__file__).parent.parent / "prompts"


class QAAgent:
    def __init__(self):
        self.client = AsyncOpenAI(api_key=OPENAI_API_KEY)
        self.system_prompt = (PROMPTS_DIR / "qa_prompt.txt").read_text(encoding="utf-8")

    async def check(self, analysis: RepoAnalysis, readme: str) -> QAResult:
        user_message = f"REPO ANALYSIS:\n{analysis.model_dump_json(indent=2)}\n\nGENERATED README:\n{readme}"
        response = await self.client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": self.system_prompt},
                {"role": "user", "content": user_message}
            ],
            temperature=0.3,
            response_format={"type": "json_object"}
        )
        response_text = response.choices[0].message.content
        data = json.loads(response_text)
        return QAResult(**data)
