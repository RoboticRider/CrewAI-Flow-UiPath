from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task
from crewai.agents.agent_builder.base_agent import BaseAgent
from crewai.mcp import MCPServerHTTP
from dotenv import load_dotenv
import os

from email_analyzer.tools.custom_tool import PDFGeneratorTool

load_dotenv()

pdf_tool = PDFGeneratorTool()


@CrewBase
class PDFCrew:
    """PDF Generation Crew"""

    agents: list[BaseAgent]
    tasks: list[Task]

    agents_config = "config/agents.yaml"
    tasks_config = "config/tasks.yaml"

    # =========================
    # AGENT
    # =========================
    @agent
    def pdf_generator(self) -> Agent:
        return Agent(
            config=self.agents_config['pdf_generator'],  # type: ignore[index]
            verbose=True,
            tools=[pdf_tool],  # ✅ attach tool
            mcps=[
                MCPServerHTTP(
                    url=os.getenv("MCP_URL"),  # ✅ MCP URL
                    headers={
                        "Authorization": os.getenv("BEARER_TOKEN")
                    },
                    streamable=True,
                    cache_tools_list=True,
                )
            ],
        )

    # =========================
    # TASK
    # =========================
    @task
    def pdf_generator_task(self) -> Task:
        return Task(
            config=self.tasks_config['pdf_generator_task'],  # type: ignore[index]
        )

    # =========================
    # CREW
    # =========================
    @crew
    def crew(self) -> Crew:
        """Creates the PDF Crew"""
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            process=Process.sequential,
            verbose=True,
        )