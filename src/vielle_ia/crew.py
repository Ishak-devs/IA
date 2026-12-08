import os
from typing import List

from crewai import Agent, Crew, Process, Task
from crewai.agents.agent_builder.base_agent import BaseAgent
from crewai.project import CrewBase, agent, crew, task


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
                    "et vérifier le travail, sans rédiger la recette ni le "
                    "rapport nutritionnel à la place des agents."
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