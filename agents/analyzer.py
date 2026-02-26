import json
import asyncio
import logging
from pathlib import Path

from openai import AsyncOpenAI
from services.github_fetcher import GitHubFetcher
from schemas.models import RepoAnalysis
from config.settings import OPENAI_API_KEY

logger = logging.getLogger(__name__)

PROMPTS_DIR = Path(__file__).parent.parent / "prompts"

KEY_FILES = [
    "requirements.txt", "pyproject.toml", "setup.py",
    "package.json", "Cargo.toml", "go.mod",
    "Dockerfile", "docker-compose.yml",
    ".env.example", ".env.sample",
    "Makefile", "Procfile",
    ".github/workflows",
]


class AnalyzerAgent:
    def __init__(self):
        self.client = AsyncOpenAI(api_key=OPENAI_API_KEY)
        self.fetcher = GitHubFetcher()
        self.system_prompt = (PROMPTS_DIR / "analyzer_prompt.txt").read_text(encoding="utf-8")

    async def analyze(self, repo_url: str) -> RepoAnalysis:
        file_tree = await asyncio.to_thread(self.fetcher.get_file_tree, repo_url)
        key_files_content = {}
        for key_file in KEY_FILES:
            if key_file in file_tree:
                key_files_content[key_file] = await asyncio.to_thread(
                    self.fetcher.get_file_content, repo_url, key_file
                )
        tree_section = "\n".join(file_tree)
        files_section = ""
        for name, content in key_files_content.items():
            files_section += f"--- {name} ---\n{content}\n\n"
        user_message = f"FILE TREE:\n{tree_section}\n\nKEY FILES:\n{files_section}"
        response = await self.client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": self.system_prompt},
                {"role": "user", "content": user_message}
            ],
            response_format={"type": "json_object"},
            temperature=0.1
        )
        response_text = response.choices[0].message.content
        data = json.loads(response_text)
        return RepoAnalysis(**data)
