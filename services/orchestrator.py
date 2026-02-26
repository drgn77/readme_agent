from agents.analyzer import AnalyzerAgent
from agents.writer import WriterAgent
from agents.qa import QAAgent


class Orchestrator:

    async def run(self, repo_url: str) -> dict:
        analyzer = AnalyzerAgent()
        writer = WriterAgent()
        qa = QAAgent()
        analysis = await analyzer.analyze(repo_url)
        readme = await writer.generate(analysis)
        qa_result = await qa.check(analysis, readme)
        return {"analysis": analysis, "readme": readme, "qa_result": qa_result}
