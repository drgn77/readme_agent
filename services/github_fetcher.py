import re

from github import Github
from config.settings import GITHUB_TOKEN

IGNORED_PATTERNS = [
    "__pycache__", "node_modules", ".git/", ".pyc",
    ".egg-info", ".venv", "venv/", ".DS_Store"
]

MAX_FILE_SIZE = 50_000  # 50KB limit


class GitHubFetcher:
    def __init__(self):
        self.client = Github(GITHUB_TOKEN) if GITHUB_TOKEN else Github()

    def parse_repo_url(self, url: str) -> tuple[str, str]:
        pattern = r"github\.com/([^/]+)/([^/\s]+)"
        match = re.search(pattern, url.rstrip("/"))
        if not match:
            raise ValueError(f"Invalid GitHub URL: {url}")
        owner = match.group(1)
        repo_name = match.group(2).replace(".git", "")
        return owner, repo_name

    def get_file_tree(self, repo_url: str) -> list[str]:
        owner, repo_name = self.parse_repo_url(repo_url)
        repo = self.client.get_repo(f"{owner}/{repo_name}")
        tree = repo.get_git_tree(repo.default_branch, recursive=True).tree
        paths = []
        for item in tree:
            if any(pattern in item.path for pattern in IGNORED_PATTERNS):
                continue
            paths.append(item.path)
        return paths

    def get_file_content(self, repo_url: str, file_path: str) -> str:
        owner, repo_name = self.parse_repo_url(repo_url)
        repo = self.client.get_repo(f"{owner}/{repo_name}")
        file = repo.get_contents(file_path)
        content = file.decoded_content.decode("utf-8")
        if len(content) > MAX_FILE_SIZE:
            content = content[:MAX_FILE_SIZE] + "\n... (truncated)"
        return content
