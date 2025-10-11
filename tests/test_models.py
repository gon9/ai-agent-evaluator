"""Tests for data models."""

import pytest
from datetime import datetime

from src.models import (
    AgentCapability,
    AgentConfig,
    BenchmarkMetrics,
    EvaluationStatus,
    EvaluationTask,
    SafetyLevel,
    StepResult,
    TaskResult,
)


def test_step_result_creation():
    """Test StepResult model creation."""
    step = StepResult(
        step_number=1,
        action="test_action",
        input_data={"key": "value"},
        output="test output",
        success=True,
        tokens_used=100,
        latency_ms=50.5,
    )

    assert step.step_number == 1
    assert step.action == "test_action"
    assert step.success is True
    assert step.tokens_used == 100
    assert step.latency_ms == 50.5


def test_task_result_duration():
    """Test TaskResult duration calculation."""
    start = datetime.now()
    result = TaskResult(
        task_id="test_001",
        task_name="Test Task",
        description="Test description",
        status=EvaluationStatus.SUCCESS,
        start_time=start,
    )

    # Initially no duration
    assert result.duration_seconds is None

    # Set end time
    result.end_time = datetime.now()
    assert result.duration_seconds is not None
    assert result.duration_seconds >= 0


def test_evaluation_task_creation():
    """Test EvaluationTask model creation."""
    task = EvaluationTask(
        task_id="plan_001",
        name="Planning Task",
        description="Test planning task",
        capability=AgentCapability.PLANNING,
        difficulty="medium",
        input_data={"goal": "Complete task"},
        max_steps=5,
    )

    assert task.task_id == "plan_001"
    assert task.capability == AgentCapability.PLANNING
    assert task.max_steps == 5
    assert task.difficulty == "medium"


def test_agent_config_creation():
    """Test AgentConfig model creation."""
    config = AgentConfig(
        name="Test Agent",
        version="1.0",
        model="gpt-4",
        provider="openai",
        capabilities=[AgentCapability.PLANNING, AgentCapability.REASONING],
    )

    assert config.name == "Test Agent"
    assert config.model == "gpt-4"
    assert len(config.capabilities) == 2
    assert AgentCapability.PLANNING in config.capabilities


def test_benchmark_metrics_calculation():
    """Test BenchmarkMetrics creation."""
    metrics = BenchmarkMetrics(
        total_tasks=10,
        successful_tasks=7,
        failed_tasks=2,
        error_tasks=1,
        average_score=0.75,
        success_rate=0.7,
        total_tokens_used=5000,
        total_cost=0.5,
        average_latency_ms=100.0,
        cost_per_task=0.05,
        tokens_per_task=500.0,
    )

    assert metrics.total_tasks == 10
    assert metrics.success_rate == 0.7
    assert metrics.average_score == 0.75
    assert metrics.cost_per_task == 0.05
