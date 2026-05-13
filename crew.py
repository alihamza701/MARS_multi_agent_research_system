"""
crew.py
-------
Orchestration layer — wires agents, tools, tasks, and I/O together.

This is the "director" of the system. It:
  1. Validates configuration.
  2. Instantiates the shared LLM.
  3. Builds the tool, agents, and tasks.
  4. Runs the CrewAI sequential process.
  5. Saves the final report via our file_writer utility.

WHY A SEQUENTIAL PROCESS?
  CrewAI supports Process.sequential and Process.hierarchical.
  Sequential is chosen here because the dependency is strict and
  linear: the Writer CANNOT start until the Researcher is done.
  There is no work that can be parallelised without risking the
  Writer hallucinating facts that weren't yet researched.

  Hierarchical (manager LLM coordinates agents) would add value
  for a 3+ agent system where tasks can run concurrently.
"""

import os
from datetime import datetime
from pathlib import Path

from crewai import Crew, Process
from langchain_openai import ChatOpenAI

from agents.research_agents import create_researcher, create_writer
from tasks.research_tasks import create_research_task, create_write_task
from tools.search_tools import get_search_tool
from utils.config import load_config
from utils.file_writer import write_report
from utils.logger import get_logger

logger = get_logger(__name__)


class ResearchCrew:
    """
    Orchestrates a two-agent research-and-write pipeline.

    Usage:
        crew = ResearchCrew()
        result = crew.run("What are the latest breakthroughs in fusion energy?")
    """

    def __init__(self) -> None:
        self.config = load_config()
        os.environ["OPENAI_API_KEY"] = self.config.openai_api_key

        # Single shared LLM instance — both agents use the same model
        # so behaviour is consistent and we only manage one connection.
        self.llm = ChatOpenAI(
            model=self.config.openai_model,
            temperature=0.3,      # Low temp → factual, less creative hallucination
            max_retries=3,        # Automatic retry on transient API errors
        )
        logger.info(
            f"ResearchCrew ready ▸ model=[bold]{self.config.openai_model}[/]  "
            f"temp=0.3"
        )

    def run(self, query: str) -> str:
        """
        Execute the full research → write pipeline for a given query.

        Args:
            query: The research question or topic to investigate.

        Returns:
            The final Markdown report as a string.

        Raises:
            ValueError: If query is empty.
            RuntimeError: If the crew run fails.
        """
        if not query or not query.strip():
            raise ValueError("Query cannot be empty.")

        logger.info(f"\n{'═' * 60}")
        logger.info(f"🚀 [bold]New research run[/]")
        logger.info(f"   Query: [italic]{query}[/]")
        logger.info(f"{'═' * 60}\n")

        # ── Build the output file path ──────────────────────────────
        # We pass this to the Task so CrewAI writes output there too.
        # Our file_writer also saves a clean copy with better naming.
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        crew_output_path = str(
            Path(self.config.output_dir) / f"crew_raw_{timestamp}.md"
        )

        # ── Assemble components ─────────────────────────────────────
        search_tool = get_search_tool(max_results=5)

        researcher = create_researcher(self.llm, search_tool)
        writer = create_writer(self.llm)

        research_task = create_research_task(researcher, query)
        write_task = create_write_task(
            writer, research_task, query, crew_output_path
        )

        # ── Run the Crew ────────────────────────────────────────────
        crew = Crew(
            agents=[researcher, writer],
            tasks=[research_task, write_task],
            process=Process.sequential,   # Researcher → Writer, strictly ordered
            verbose=True,                 # Shows each agent's ReAct reasoning chain
        )

        try:
            logger.info("⚙️  Starting crew run...")
            result = crew.kickoff()
            report_content = str(result)
        except Exception as exc:
            logger.error(f"Crew run failed: {exc}")
            raise RuntimeError(f"Research pipeline failed: {exc}") from exc

        # ── Persist the clean report ────────────────────────────────
        saved_path = write_report(report_content, query, self.config.output_dir)

        logger.info(f"\n{'═' * 60}")
        logger.info("✅ [bold green]Research complete![/]")
        logger.info(f"   Report → {saved_path}")
        logger.info(f"{'═' * 60}\n")

        return report_content
