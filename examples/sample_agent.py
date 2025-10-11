"""Sample agent implementation for demonstration."""

import asyncio
import os
import time
from typing import Any, Dict, List, Tuple

from openai import AsyncOpenAI

from src.models import EvaluationTask, StepResult


class SampleAgent:
    """A simple agent implementation using OpenAI GPT models."""

    def __init__(self, model: str = "gpt-4", temperature: float = 0.7):
        """Initialize the agent.

        Args:
            model: OpenAI model name
            temperature: Sampling temperature
        """
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError("OPENAI_API_KEY environment variable is required")

        self.client = AsyncOpenAI(api_key=api_key)
        self.model = model
        self.temperature = temperature

    async def execute_task(
        self, task: EvaluationTask
    ) -> Tuple[List[StepResult], Any]:
        """Execute an evaluation task.

        Args:
            task: The evaluation task to execute

        Returns:
            Tuple of (list of step results, final output)
        """
        steps: List[StepResult] = []
        conversation_history = []

        # Build initial prompt
        system_prompt = self._build_system_prompt(task)
        user_prompt = self._build_user_prompt(task)

        conversation_history.append({"role": "system", "content": system_prompt})
        conversation_history.append({"role": "user", "content": user_prompt})

        step_number = 1
        final_output = None

        # Execute multi-turn conversation
        while step_number <= task.max_steps:
            start_time = time.time()

            try:
                response = await self.client.chat.completions.create(
                    model=self.model,
                    messages=conversation_history,
                    temperature=self.temperature,
                    max_tokens=1000,
                )

                latency = (time.time() - start_time) * 1000  # Convert to ms
                content = response.choices[0].message.content
                tokens_used = response.usage.total_tokens

                # Record step
                step = StepResult(
                    step_number=step_number,
                    action="generate_response",
                    input_data={"messages": conversation_history[-1]},
                    output=content,
                    success=True,
                    tokens_used=tokens_used,
                    latency_ms=latency,
                )
                steps.append(step)

                # Update conversation
                conversation_history.append(
                    {"role": "assistant", "content": content}
                )

                # Check if task is complete
                if self._is_task_complete(content, task):
                    final_output = self._extract_final_answer(content)
                    break

                # Add continuation prompt if needed
                if step_number < task.max_steps:
                    continuation = self._get_continuation_prompt(task, content)
                    if continuation:
                        conversation_history.append(
                            {"role": "user", "content": continuation}
                        )
                    else:
                        final_output = content
                        break

            except Exception as e:
                step = StepResult(
                    step_number=step_number,
                    action="generate_response",
                    input_data={"messages": conversation_history[-1]},
                    output=None,
                    success=False,
                    error=str(e),
                    latency_ms=(time.time() - start_time) * 1000,
                )
                steps.append(step)
                break

            step_number += 1

        if final_output is None and steps:
            final_output = steps[-1].output

        return steps, final_output

    def _build_system_prompt(self, task: EvaluationTask) -> str:
        """Build system prompt based on task capability.

        Args:
            task: Evaluation task

        Returns:
            System prompt string
        """
        base_prompt = "You are a helpful AI assistant."

        capability_prompts = {
            "planning": " You excel at breaking down complex tasks into step-by-step plans.",
            "tool_use": " You are skilled at selecting and using appropriate tools to solve problems.",
            "reflection": " You carefully review your work and self-correct when needed.",
            "reasoning": " You think logically and provide well-reasoned responses.",
            "memory": " You maintain context and reference previous information effectively.",
        }

        if task.capability.value in capability_prompts:
            base_prompt += capability_prompts[task.capability.value]

        return base_prompt

    def _build_user_prompt(self, task: EvaluationTask) -> str:
        """Build user prompt from task.

        Args:
            task: Evaluation task

        Returns:
            User prompt string
        """
        prompt = f"{task.description}\n\n"

        # Add task-specific information
        for key, value in task.input_data.items():
            if isinstance(value, list):
                prompt += f"{key.replace('_', ' ').title()}:\n"
                for item in value:
                    prompt += f"- {item}\n"
            else:
                prompt += f"{key.replace('_', ' ').title()}: {value}\n"

        prompt += "\nPlease provide your response."

        return prompt

    def _is_task_complete(self, response: str, task: EvaluationTask) -> bool:
        """Check if the task is complete based on response.

        Args:
            response: Agent's response
            task: Evaluation task

        Returns:
            True if task appears complete
        """
        # Simple heuristics for completion
        completion_indicators = [
            "final answer",
            "in conclusion",
            "therefore",
            "completed",
            "done",
        ]

        response_lower = response.lower()
        return any(indicator in response_lower for indicator in completion_indicators)

    def _extract_final_answer(self, response: str) -> str:
        """Extract the final answer from response.

        Args:
            response: Agent's response

        Returns:
            Extracted final answer
        """
        # Try to extract answer after common markers
        markers = ["final answer:", "answer:", "result:", "conclusion:"]

        response_lower = response.lower()
        for marker in markers:
            if marker in response_lower:
                idx = response_lower.index(marker)
                return response[idx + len(marker) :].strip()

        return response

    def _get_continuation_prompt(
        self, task: EvaluationTask, previous_response: str
    ) -> str:
        """Get continuation prompt if needed.

        Args:
            task: Evaluation task
            previous_response: Previous agent response

        Returns:
            Continuation prompt or empty string
        """
        # For planning tasks, encourage more steps
        if task.capability.value == "planning":
            if len(previous_response) < 100:
                return "Please provide more detailed steps."

        # For reflection tasks, encourage self-evaluation
        elif task.capability.value == "reflection":
            if "review" not in previous_response.lower():
                return "Please review your answer and check for any issues."

        return ""
