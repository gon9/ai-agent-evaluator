"""Tests for benchmark tasks."""

import pytest

from src.benchmarks import PlanningBenchmark, ReflectionBenchmark, ToolUseBenchmark
from src.models import AgentCapability


class TestPlanningBenchmark:
    """Test cases for Planning Benchmark."""

    def test_get_tasks(self):
        """Test getting planning tasks."""
        tasks = PlanningBenchmark.get_tasks()

        assert len(tasks) > 0
        assert all(t.capability == AgentCapability.PLANNING for t in tasks)
        assert all(hasattr(t, "task_id") for t in tasks)
        assert all(hasattr(t, "name") for t in tasks)

    def test_task_difficulties(self):
        """Test that tasks have various difficulties."""
        tasks = PlanningBenchmark.get_tasks()
        difficulties = set(t.difficulty for t in tasks)

        assert "easy" in difficulties or "medium" in difficulties or "hard" in difficulties


class TestToolUseBenchmark:
    """Test cases for Tool Use Benchmark."""

    def test_get_tasks(self):
        """Test getting tool use tasks."""
        tasks = ToolUseBenchmark.get_tasks()

        assert len(tasks) > 0
        assert all(t.capability == AgentCapability.TOOL_USE for t in tasks)

    def test_tasks_have_tools(self):
        """Test that tool use tasks specify required tools."""
        tasks = ToolUseBenchmark.get_tasks()

        # At least some tasks should specify required tools
        tasks_with_tools = [t for t in tasks if t.requires_tools]
        assert len(tasks_with_tools) > 0


class TestReflectionBenchmark:
    """Test cases for Reflection Benchmark."""

    def test_get_tasks(self):
        """Test getting reflection tasks."""
        tasks = ReflectionBenchmark.get_tasks()

        assert len(tasks) > 0
        assert all(t.capability == AgentCapability.REFLECTION for t in tasks)

    def test_tasks_have_evaluation_criteria(self):
        """Test that tasks have evaluation criteria."""
        tasks = ReflectionBenchmark.get_tasks()

        for task in tasks:
            assert task.evaluation_criteria is not None
            assert len(task.evaluation_criteria) > 0
