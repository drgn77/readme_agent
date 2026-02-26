# readme-agent

A Discord bot that automatically generates professional README files for GitHub repositories using a multi-agent AI pipeline. Point it at any public repository, and it returns a structured, fact-checked README in under a minute.

---

## Demo

![Discord bot demo](assets/demo.png)

---

## Architecture

The bot is built around a three-stage sequential pipeline, where each stage has a single, well-defined responsibility:

```
User (/analyze) → Orchestrator → Analyzer → Writer → QA → Discord response
```

**Why this architecture?**

Splitting the work across three specialized agents avoids the quality problems that come from asking a single LLM call to do everything at once. Each agent operates on a different level of abstraction:

- **Analyzer** deals with raw repository data — no writing, no formatting.
- **Writer** deals purely with prose — it never touches the GitHub API.
- **QA** acts as an independent verifier — it has no attachment to the output it is reviewing, which makes hallucination detection more reliable.

This separation also makes each agent independently testable and replaceable. If the writer model is swapped or the QA prompt is tightened, the other stages are unaffected.

---

## Tech Stack

| Technology | Role |
|---|---|
| Python 3.11+ | Primary language |
| discord.py | Discord bot framework and slash command handling |
| OpenAI API (`gpt-4o-mini`) | LLM backend for all three agents |
| PyGithub | GitHub REST API client for fetching repository data |
| Pydantic v2 | Structured output validation and data modeling |
| python-dotenv | Environment variable management |

`gpt-4o-mini` was chosen for its balance between speed and quality on structured tasks — the Analyzer and QA agents use JSON mode to guarantee parseable output.

---

## Project Structure

```
readme_agent/
├── bot/
│   └── main.py              # Discord bot entry point, slash command handlers
├── agents/
│   ├── analyzer.py          # AnalyzerAgent — fetches and analyzes the repository
│   ├── writer.py            # WriterAgent — generates the README from analysis
│   └── qa.py                # QAAgent — fact-checks the README against the analysis
├── services/
│   ├── orchestrator.py      # Runs the Analyzer → Writer → QA pipeline
│   └── github_fetcher.py    # GitHub API wrapper (file tree, file contents)
├── schemas/
│   └── models.py            # Pydantic models: RepoAnalysis, QAResult, QAIssue
├── prompts/
│   ├── analyzer_prompt.txt  # System prompt for AnalyzerAgent
│   ├── writer_prompt.txt    # System prompt for WriterAgent
│   └── qa_prompt.txt        # System prompt for QAAgent
├── config/
│   └── settings.py          # Loads environment variables
├── tmp/                     # Temporary storage for generated README files
└── requirements.txt
```

---

## Getting Started

### Prerequisites

- Python 3.11 or higher
- A Discord application with a bot token ([Discord Developer Portal](https://discord.com/developers/applications))
- An OpenAI API key
- A GitHub personal access token (increases rate limits; read-only scope is sufficient)

### Installation

```bash
# Clone the repository
git clone https://github.com/your-username/readme-agent.git
cd readme-agent

# Create and activate a virtual environment
python -m venv .venv
source .venv/bin/activate        # Linux / macOS
.venv\Scripts\activate           # Windows

# Install dependencies
pip install -r requirements.txt
```

### Environment Setup

Create a `.env` file in the project root:

```
DISCORD_TOKEN=your_discord_bot_token
OPENAI_API_KEY=your_openai_api_key
GITHUB_TOKEN=your_github_personal_access_token
```

| Variable | Description |
|---|---|
| `DISCORD_TOKEN` | Bot token from the Discord Developer Portal |
| `OPENAI_API_KEY` | Your OpenAI API key |
| `GITHUB_TOKEN` | GitHub personal access token |

### Running the Bot

```bash
# From the project root
PYTHONPATH=. python bot/main.py
```

On Windows:

```powershell
$env:PYTHONPATH="."; python bot/main.py
```

The bot will log a confirmation when connected and slash commands are synced.

---

## How It Works

1. User runs `/analyze <github_url>` in Discord.
2. The bot immediately defers the interaction and sends a status message.
3. `Orchestrator.run()` executes the pipeline:
   - **Analyzer** fetches the file tree and key files (e.g. `requirements.txt`, `Dockerfile`) from GitHub via PyGithub. It sends this data to `gpt-4o-mini` and receives a structured `RepoAnalysis` JSON object back.
   - **Writer** receives the `RepoAnalysis` object and generates a full Markdown README.
   - **QA** receives both the `RepoAnalysis` and the generated README. It checks every factual claim for hallucinations and returns a `QAResult` with a pass/fail verdict and a list of issues.
4. The bot sends a Discord embed showing the repository name, summary, tech stack, and QA result (green for pass, red for fail). The generated `README.md` is attached as a file.

All three LLM calls are fully async and do not block the Discord event loop.

---

## Discord Commands

| Command | Description |
|---|---|
| `/analyze <repo_url>` | Analyzes a public GitHub repository and returns a generated README along with a QA report. The URL must start with `https://github.com/`. |

---

## AI Agents

### AnalyzerAgent

**File:** `agents/analyzer.py`

| | |
|---|---|
| **Input** | GitHub repository URL |
| **What it does** | Fetches the full file tree and contents of key files (dependency manifests, Dockerfiles, env examples, CI configs) using the GitHub API. Sends the raw data to the LLM with a strict extraction prompt. |
| **Output** | A validated `RepoAnalysis` Pydantic object containing: repo name, primary language, tech stack, dependencies, project type, entry points, env variables, Docker/test flags, file count, key directories, and a 2-3 sentence summary. |
| **Model** | `gpt-4o-mini` — `response_format: json_object`, `temperature: 0.1` |

### WriterAgent

**File:** `agents/writer.py`

| | |
|---|---|
| **Input** | `RepoAnalysis` object (serialized to JSON) |
| **What it does** | Generates a complete, formatted `README.md` following a fixed section order defined in the system prompt. Only uses information present in the analysis — no invention. |
| **Output** | Raw Markdown string |
| **Model** | `gpt-4o-mini` — `temperature: 0.3` |

### QAAgent

**File:** `agents/qa.py`

| | |
|---|---|
| **Input** | `RepoAnalysis` object + generated README Markdown |
| **What it does** | Cross-references every factual claim in the README against the analysis: technologies, file paths, features, commands, environment variables, Docker/test claims. Flags hallucinations with severity `error` or `warning`. |
| **Output** | A `QAResult` object with a boolean `passed` field and a list of `QAIssue` objects, each containing severity, section, the problematic claim, and the reason it was flagged. |
| **Model** | `gpt-4o-mini` — `response_format: json_object`, `temperature: 0.3` |
