"""Example agent with full Langfuse integration using decorators."""

import asyncio
import os
import time
from typing import Any, Dict, List, Tuple

from openai import AsyncOpenAI

from src.models import EvaluationTask, StepResult


class LangfuseAgent:
    """Agent with native Langfuse tracing using decorators."""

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
        """Execute an evaluation task with automatic tracing.

        Args:
            task: The evaluation task to execute

        Returns:
            Tuple of (list of step results, final output)
        """
        # Task metadata will be automatically captured by observe decorator

        steps: List[StepResult] = []

        # Build initial prompt
        system_prompt = self._build_system_prompt(task)
        user_prompt = self._build_user_prompt(task)

        # Execute multi-turn conversation
        final_output = await self._multi_turn_execution(
            task, system_prompt, user_prompt, steps
        )

        # Score will be added separately via evaluator backend

        return steps, final_output

    async def _multi_turn_execution(
        self,
        task: EvaluationTask,
        system_prompt: str,
        user_prompt: str,
        steps: List[StepResult],
    ) -> Any:
        """Execute multi-turn conversation.

        Args:
            task: Evaluation task
            system_prompt: System prompt
            user_prompt: User prompt
            steps: List to append steps to

        Returns:
            Final output
        """
        conversation_history = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ]

        step_number = 1
        final_output = None

        while step_number <= task.max_steps:
            response, step = await self._execute_llm_call(
                conversation_history, step_number
            )

            if step:
                steps.append(step)

            if not response:
                break

            content = response.choices[0].message.content
            conversation_history.append({"role": "assistant", "content": content})

            if self._is_task_complete(content, task):
                final_output = self._extract_final_answer(content)
                break

            if step_number < task.max_steps:
                continuation = self._get_continuation_prompt(task, content)
                if continuation:
                    conversation_history.append({"role": "user", "content": continuation})
                else:
                    final_output = content
                    break

            step_number += 1

        return final_output or (steps[-1].output if steps else None)

    async def _execute_llm_call(
        self, messages: List[Dict], step_number: int
    ) -> Tuple[Any, StepResult]:
        """Execute a single LLM call with tracing.

        Args:
            messages: Conversation history
            step_number: Current step number

        Returns:
            Tuple of (response, step result)
        """
        start_time = time.time()

        try:
            # Observation is automatically captured by @observe decorator

            response = await self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=self.temperature,
                max_tokens=1000,
            )

            latency = (time.time() - start_time) * 1000
            content = response.choices[0].message.content
            tokens_used = response.usage.total_tokens

            # Usage and output automatically tracked

            step = StepResult(
                step_number=step_number,
                action="generate_response",
                input_data={"messages": messages[-1]},
                output=content,
                success=True,
                tokens_used=tokens_used,
                latency_ms=latency,
            )

            return response, step

        except Exception as e:
            latency = (time.time() - start_time) * 1000

            # Error automatically captured

            step = StepResult(
                step_number=step_number,
                action="generate_response",
                input_data={"messages": messages[-1]},
                output=None,
                success=False,
                error=str(e),
                latency_ms=latency,
            )

            return None, step

    def _build_system_prompt(self, task: EvaluationTask) -> str:
        """Build system prompt based on task capability."""
        base_prompt = "You are a helpful AI assistant."

        capability_prompts = {
            "planning": " You excel at breaking down complex tasks into step-by-step plans.",
            "tool_use": " You are skilled at selecting and using appropriate tools.",
            "reflection": " You carefully review your work and self-correct when needed.",
            "reasoning": " You think logically and provide well-reasoned responses.",
            "memory": " You maintain context and reference previous information effectively.",
        }

        if task.capability.value in capability_prompts:
            base_prompt += capability_prompts[task.capability.value]

        return base_prompt

    def _build_user_prompt(self, task: EvaluationTask) -> str:
        """Build user prompt from task."""
        prompt = f"{task.description}\n\n"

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
        """Check if the task is complete based on response."""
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
        """Extract the final answer from response."""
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
        """Get continuation prompt if needed."""
        if task.capability.value == "planning":
            if len(previous_response) < 100:
                return "Please provide more detailed steps."

        elif task.capability.value == "reflection":
            if "review" not in previous_response.lower():
                return "Please review your answer and check for any issues."

        return ""
