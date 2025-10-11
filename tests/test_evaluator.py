"""Tests for evaluator."""

import pytest
from datetime import datetime

from src.evaluator import AgentEvaluator
from src.models import (
    AgentCapability,
    AgentConfig,
    EvaluationStatus,
    EvaluationTask,
    StepResult,
    TaskResult,
)


@pytest.fixture
def agent_config():
    """Create a test agent configuration."""
    return AgentConfig(
        name="Test Agent",
        version="1.0",
        model="gpt-4",
        provider="openai",
        capabilities=[AgentCapability.PLANNING],
    )


@pytest.fixture
def evaluator(agent_config):
    """Create an evaluator instance."""
    return AgentEvaluator(agent_config=agent_config, verbose=False)


@pytest.fixture
def simple_task():
    """Create a simple evaluation task."""
    return EvaluationTask(
        task_id="test_001",
        name="Simple Test",
        description="A simple test task",
        capability=AgentCapability.PLANNING,
        difficulty="easy",
        input_data={"goal": "test"},
        expected_output="success",
        max_steps=3,
    )


class TestAgentEvaluator:
    """Test cases for AgentEvaluator."""

    def test_evaluate_success_with_expected_output(self, evaluator):
        """Test success evaluation with expected output."""
        assert evaluator._evaluate_success("success", "success", {}) is True
        assert evaluator._evaluate_success("fail", "success", {}) is False

    def test_evaluate_success_with_criteria_contains(self, evaluator):
        """Test success evaluation with contains criteria."""
        criteria = {"type": "contains", "target": "hello"}
        assert evaluator._evaluate_success("hello world", None, criteria) is True
        assert evaluator._evaluate_success("goodbye", None, criteria) is False

    def test_evaluate_success_with_criteria_regex(self, evaluator):
        """Test success evaluation with regex criteria."""
        criteria = {"type": "regex", "pattern": r"\d{3}"}
        assert evaluator._evaluate_success("code 123", None, criteria) is True
        assert evaluator._evaluate_success("no digits", None, criteria) is False

    def test_calculate_score_success(self, evaluator, simple_task):
        """Test score calculation for successful task."""
        result = TaskResult(
            task_id="test_001",
            task_name="Test",
            description="Test",
            status=EvaluationStatus.SUCCESS,
            success=True,
        )
        result.steps = [
            StepResult(
                step_number=1,
                action="test",
                input_data={},
                output="test",
                success=True,
            )
        ]

        score = evaluator._calculate_score(result, simple_task)
        assert score == 1.0

    def test_calculate_score_failure(self, evaluator, simple_task):
        """Test score calculation for failed task."""
        result = TaskResult(
            task_id="test_001",
            task_name="Test",
            description="Test",
            status=EvaluationStatus.FAILURE,
            success=False,
        )
        result.steps = []

        score = evaluator._calculate_score(result, simple_task)
        assert score == 0.0

    def test_calculate_score_partial_credit(self, evaluator, simple_task):
        """Test partial credit for attempted steps."""
        result = TaskResult(
            task_id="test_001",
            task_name="Test",
            description="Test",
            status=EvaluationStatus.FAILURE,
            success=False,
        )
        result.steps = [
            StepResult(
                step_number=1,
                action="test",
                input_data={},
                output="test",
                success=True,
            )
        ]

        score = evaluator._calculate_score(result, simple_task)
        assert score > 0.0
        assert score < 1.0

    @pytest.mark.asyncio
    async def test_evaluate_task_success(self, evaluator, simple_task):
        """Test successful task evaluation."""

        async def mock_executor(task):
            steps = [
                StepResult(
                    step_number=1,
                    action="complete",
                    input_data=task.input_data,
                    output="success",
                    success=True,
                    tokens_used=50,
                )
            ]
            return steps, "success"

        result = await evaluator.evaluate_task(simple_task, mock_executor)

        assert result.status == EvaluationStatus.SUCCESS
        assert result.success is True
        assert result.score > 0.0
        assert len(result.steps) == 1

    @pytest.mark.asyncio
    async def test_evaluate_task_timeout(self, evaluator, simple_task):
        """Test task evaluation with timeout."""
        import asyncio

        async def slow_executor(task):
            await asyncio.sleep(10)  # Longer than timeout
            return [], "timeout"

        simple_task.timeout_seconds = 1
        result = await evaluator.evaluate_task(simple_task, slow_executor)

        assert result.status == EvaluationStatus.ERROR
        assert "timeout" in result.error_message.lower()
