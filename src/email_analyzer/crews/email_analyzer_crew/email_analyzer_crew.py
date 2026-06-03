from crewai import Agent, Crew, Process, Task
from crewai.agents.agent_builder.base_agent import BaseAgent
from crewai.project import CrewBase, agent, crew, task


@CrewBase
class EmailAnalyzerCrew:
    """Invoice Extraction + Decision Crew"""

    agents: list[BaseAgent]
    tasks: list[Task]

    agents_config = "config/agents.yaml"
    tasks_config = "config/tasks.yaml"

    # =========================
    # AGENTS
    # =========================

    @agent
    def email_analyzer(self) -> Agent:
        return Agent(
            config=self.agents_config["email_analyzer"],
            verbose=True,
        )

    @agent
    def invoice_analyzer(self) -> Agent:
        return Agent(
            config=self.agents_config["invoice_analyzer"],
            verbose=True,
        )

    # =========================
    # TASKS
    # =========================

    @task
    def email_analyzer_task(self) -> Task:
        return Task(
            config=self.tasks_config["email_analyzer_task"],
        )

    @task
    def invoice_analyzer_task(self) -> Task:
        return Task(
            config=self.tasks_config["invoice_analyzer_task"],
        )

    # =========================
    # CREW
    # =========================

    @crew
    def crew(self) -> Crew:
        """Creates the Invoice Processing Crew"""

        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            process=Process.sequential,
            verbose=True,
        )