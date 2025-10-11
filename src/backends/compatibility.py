"""Compatibility layer to maintain existing API while using Langfuse backend."""

from typing import List, Optional

from ..models import BenchmarkResult, TaskResult
from .langfuse_backend import LangfuseBackend


class CompatibilityLayer:
    """Maintains compatibility with existing API while using Langfuse."""

    def __init__(self, langfuse_backend: LangfuseBackend):
        """Initialize compatibility layer.

        Args:
            langfuse_backend: Langfuse backend instance
        """
        self.backend = langfuse_backend

    def enhance_task_result(self, result: TaskResult) -> TaskResult:
        """Enhance TaskResult with Langfuse data.

        Args:
            result: Original task result

        Returns:
            Enhanced task result with Langfuse trace ID
        """
        if not self.backend.enabled:
            return result

        # Add Langfuse metadata to result
        if result.metadata is None:
            result.metadata = {}

        # Store dashboard URL for easy access
        if hasattr(result, "trace_id") and result.metadata.get("langfuse_trace_id"):
            trace_id = result.metadata["langfuse_trace_id"]
            result.metadata["langfuse_dashboard_url"] = self.backend.get_dashboard_url(
                trace_id
            )

        return result

    def enhance_benchmark_result(
        self, result: BenchmarkResult
    ) -> BenchmarkResult:
        """Enhance BenchmarkResult with Langfuse data.

        Args:
            result: Original benchmark result

        Returns:
            Enhanced benchmark result
        """
        if not self.backend.enabled:
            return result

        # Enhance each task result
        result.task_results = [
            self.enhance_task_result(task_result)
            for task_result in result.task_results
        ]

        # Add overall dashboard link
        result.environment["langfuse_dashboard"] = self.backend.get_dashboard_url()

        return result

    def extract_steps_from_langfuse(
        self, trace_id: str
    ) -> Optional[List]:
        """Extract steps from Langfuse trace (for future implementation).

        Args:
            trace_id: Langfuse trace ID

        Returns:
            List of steps or None
        """
        # This could be implemented to fetch trace data from Langfuse
        # and convert it back to StepResult format if needed
        # For now, we rely on the agent to provide StepResult objects
        return None
