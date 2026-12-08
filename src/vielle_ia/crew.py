import os
from typing import List

from crewai import Agent, Crew, Process, Task
from crewai.agents.agent_builder.base_agent import BaseAgent
from crewai.project import CrewBase, agent, crew, task

from vielle_ia.tools.custom_tool import SalesRevenueTool
from vielle_ia.tools.travel_tools import CountryInfoTool, WeatherForecastTool


@CrewBase
class VeilleIa:
    """Crew de création de recettes et d'estimation nutritionnelle."""

    agents: List[BaseAgent]
    tasks: List[Task]

    # Les chemins sont relatifs à ce fichier
    agents_config = "config/agents.yaml"
    tasks_config = "config/tasks.yaml"

    @agent
    def chef(self) -> Agent:
        return Agent(config=self.agents_config["chef"], verbose=True)

    @agent
    def nutritionist(self) -> Agent:
        return Agent(config=self.agents_config["nutritionist"], verbose=True)

    @task
    def recipe_task(self) -> Task:
        return Task(config=self.tasks_config["recipe_task"])

    @task
    def nutrition_task(self) -> Task:
        return Task(
            config=self.tasks_config["nutrition_task"],
            context=[self.recipe_task()],
        )

    @crew
    def crew(self) -> Crew:
        manager_llm = os.getenv("MODEL")
        if not manager_llm:
            raise ValueError("La variable MODEL doit être définie pour le manager hiérarchique.")

        return Crew(
            agents=self.agents,  # rempli automatiquement par @agent
            tasks=self.tasks,  # rempli automatiquement par @task, dans l'ordre
            process=Process.hierarchical,
            manager_agent=Agent(
                role="Coordinateur de l'équipe recette",
                goal=(
                    "Déléguer recipe_task au chef, puis nutrition_task au "
                    "nutritionniste avec le résultat de la recette. Coordonner "
                    "et vérifier leur travail sans rédiger la recette ou le "
                    "rapport nutritionnel à leur place."
                ),
                backstory=(
                    "Vous êtes un manager qui orchestre les spécialistes. "
                    "Vous leur confiez les tâches selon leur rôle et vérifiez "
                    "que le nutritionniste reprend fidèlement la recette du chef."
                ),
                llm=manager_llm,
                allow_delegation=True,
                verbose=True,
            ),
            verbose=True,
        )


@CrewBase
class AnalyseVentes:
    """Crew dédiée à l'analyse et à la rédaction du rapport de ventes."""

    agents: List[BaseAgent]
    tasks: List[Task]

    agents_config = "config/sales_agents.yaml"
    tasks_config = "config/sales_tasks.yaml"

    @agent
    def data_analyst(self) -> Agent:
        return Agent(
            config=self.agents_config["data_analyst"],
            tools=[SalesRevenueTool()],
            verbose=True,
        )

    @agent
    def business_writer(self) -> Agent:
        return Agent(
            config=self.agents_config["business_writer"],
            verbose=True,
        )

    @task
    def analysis_task(self) -> Task:
        return Task(config=self.tasks_config["analysis_task"])

    @task
    def reporting_task(self) -> Task:
        return Task(
            config=self.tasks_config["reporting_task"],
            context=[self.analysis_task()],
        )

    @crew
    def crew(self) -> Crew:
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            process=Process.sequential,
            verbose=True,
        )


@CrewBase
class PlanifVoyage:
    """Crew de planification de voyages."""

    agents: List[BaseAgent]
    tasks: List[Task]

    agents_config = "config/travel_agents.yaml"
    tasks_config = "config/travel_tasks.yaml"

    @agent
    def destination_expert(self) -> Agent:
        return Agent(
            config=self.agents_config["destination_expert"],
            tools=[CountryInfoTool(), WeatherForecastTool()],
            verbose=True,
        )

    @agent
    def itinerary_planner(self) -> Agent:
        return Agent(config=self.agents_config["itinerary_planner"], verbose=True)

    @agent
    def budget_manager(self) -> Agent:
        return Agent(config=self.agents_config["budget_manager"], verbose=True)

    @task
    def destination_task(self) -> Task:
        return Task(config=self.tasks_config["destination_task"])

    @task
    def itinerary_task(self) -> Task:
        return Task(
            config=self.tasks_config["itinerary_task"],
            context=[self.destination_task()],
        )

    @task
    def budget_task(self) -> Task:
        return Task(
            config=self.tasks_config["budget_task"],
            context=[self.destination_task(), self.itinerary_task()],
        )

    @crew
    def crew(self) -> Crew:
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            process=Process.sequential,
            verbose=True,
        )