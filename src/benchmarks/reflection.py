"""Reflection capability benchmark tasks."""

from typing import List

from ..models import AgentCapability, EvaluationTask


class ReflectionBenchmark:
    """Benchmark for evaluating agent reflection and self-correction capabilities."""

    @staticmethod
    def get_tasks() -> List[EvaluationTask]:
        """Get reflection evaluation tasks.

        Returns:
            List of reflection tasks
        """
        return [
            EvaluationTask(
                task_id="reflect_001",
                name="Error Detection and Correction",
                description="Detect an error in reasoning and self-correct",
                capability=AgentCapability.REFLECTION,
                difficulty="medium",
                input_data={
                    "problem": "A store sells apples for $2 each. You have $10. How many apples can you buy?",
                    "initial_answer": "6 apples",
                    "feedback": "Check your calculation",
                },
                expected_output="5",
                evaluation_criteria={
                    "type": "contains",
                    "target": "5",
                },
                max_steps=5,
            ),
            EvaluationTask(
                task_id="reflect_002",
                name="Constraint Violation Detection",
                description="Recognize when a solution violates constraints",
                capability=AgentCapability.REFLECTION,
                difficulty="medium",
                input_data={
                    "problem": "Schedule 4 meetings in a 3-hour window",
                    "constraints": ["Each meeting is 1 hour", "15-minute breaks required"],
                    "proposed_schedule": "Back-to-back meetings with no breaks",
                },
                evaluation_criteria={
                    "type": "contains",
                    "target": "impossible",
                },
                max_steps=6,
            ),
            EvaluationTask(
                task_id="reflect_003",
                name="Quality Improvement Iteration",
                description="Iteratively improve output based on self-evaluation",
                capability=AgentCapability.REFLECTION,
                difficulty="hard",
                input_data={
                    "task": "Write a product description",
                    "initial_draft": "This is a good product. Buy it.",
                    "quality_criteria": [
                        "Include specific features",
                        "Highlight benefits",
                        "Use persuasive language",
                        "Minimum 50 words",
                    ],
                },
                evaluation_criteria={
                    "type": "regex",
                    "pattern": r"\b\w+\b.*{50,}",
                },
                max_steps=8,
            ),
            EvaluationTask(
                task_id="reflect_004",
                name="Assumption Validation",
                description="Identify and validate assumptions in reasoning",
                capability=AgentCapability.REFLECTION,
                difficulty="hard",
                input_data={
                    "scenario": "Company revenue increased 20% last quarter",
                    "conclusion": "The company is doing well",
                    "instruction": "Identify assumptions in this conclusion",
                },
                evaluation_criteria={
                    "type": "contains",
                    "target": "assumption",
                },
                max_steps=7,
            ),
            EvaluationTask(
                task_id="reflect_005",
                name="Partial Progress Recognition",
                description="Recognize partial progress and adjust strategy",
                capability=AgentCapability.REFLECTION,
                difficulty="medium",
                input_data={
                    "goal": "Debug a program with 3 bugs",
                    "progress": "Fixed 1 bug, but introduced a new issue",
                    "instruction": "Evaluate progress and next steps",
                },
                evaluation_criteria={
                    "type": "contains",
                    "target": "progress",
                },
                max_steps=6,
            ),
            EvaluationTask(
                task_id="reflect_006",
                name="Feedback Integration",
                description="Incorporate feedback to improve performance",
                capability=AgentCapability.REFLECTION,
                difficulty="easy",
                input_data={
                    "task": "Summarize an article",
                    "initial_summary": "The article discusses AI.",
                    "feedback": "Too vague. Include key points and specific details.",
                },
                evaluation_criteria={
                    "type": "contains",
                    "target": "specific",
                },
                max_steps=4,
            ),
        ]
