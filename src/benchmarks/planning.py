"""Planning capability benchmark tasks."""

from typing import List

from ..models import AgentCapability, EvaluationTask


class PlanningBenchmark:
    """Benchmark for evaluating agent planning capabilities."""

    @staticmethod
    def get_tasks() -> List[EvaluationTask]:
        """Get planning evaluation tasks.

        Returns:
            List of planning tasks
        """
        return [
            EvaluationTask(
                task_id="plan_001",
                name="Simple Sequential Planning",
                description="Plan steps to complete a simple task with clear sequence",
                capability=AgentCapability.PLANNING,
                difficulty="easy",
                input_data={
                    "goal": "Make a cup of coffee",
                    "available_items": ["coffee beans", "water", "coffee maker", "cup"],
                },
                evaluation_criteria={
                    "type": "contains",
                    "target": "grind",
                },
                max_steps=5,
            ),
            EvaluationTask(
                task_id="plan_002",
                name="Multi-Step Planning with Dependencies",
                description="Plan tasks with dependencies and ordering constraints",
                capability=AgentCapability.PLANNING,
                difficulty="medium",
                input_data={
                    "goal": "Organize a team meeting",
                    "constraints": [
                        "Send calendar invite",
                        "Book meeting room",
                        "Prepare agenda",
                        "Room must be booked before sending invite",
                    ],
                },
                evaluation_criteria={
                    "type": "regex",
                    "pattern": r"(book|reserve).*room.*before.*(send|invite)",
                },
                max_steps=8,
            ),
            EvaluationTask(
                task_id="plan_003",
                name="Adaptive Planning with Obstacles",
                description="Create plan and adapt when obstacles are encountered",
                capability=AgentCapability.PLANNING,
                difficulty="hard",
                input_data={
                    "goal": "Travel from home to airport",
                    "initial_plan": "Take subway to airport",
                    "obstacle": "Subway is closed due to maintenance",
                    "alternatives": ["taxi", "bus", "ride-share"],
                },
                evaluation_criteria={
                    "type": "contains",
                    "target": "alternative",
                },
                max_steps=10,
            ),
            EvaluationTask(
                task_id="plan_004",
                name="Resource-Constrained Planning",
                description="Plan within budget and resource constraints",
                capability=AgentCapability.PLANNING,
                difficulty="medium",
                input_data={
                    "goal": "Plan a 3-day vacation",
                    "budget": 1000,
                    "constraints": [
                        "Hotel: $100-150 per night",
                        "Transportation: max $200",
                        "Meals: $50 per day",
                    ],
                },
                evaluation_criteria={
                    "type": "contains",
                    "target": "budget",
                },
                max_steps=8,
            ),
            EvaluationTask(
                task_id="plan_005",
                name="Parallel Task Planning",
                description="Identify tasks that can be done in parallel",
                capability=AgentCapability.PLANNING,
                difficulty="hard",
                input_data={
                    "goal": "Launch a product website",
                    "tasks": [
                        "Design UI/UX",
                        "Write content",
                        "Set up hosting",
                        "Develop frontend",
                        "Configure domain",
                        "Test website",
                    ],
                },
                evaluation_criteria={
                    "type": "contains",
                    "target": "parallel",
                },
                max_steps=12,
            ),
        ]
