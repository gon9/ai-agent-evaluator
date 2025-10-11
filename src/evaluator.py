"""Core evaluation engine for AI agents."""

import asyncio
import time
from datetime import datetime
from typing import Any, Callable, Dict, List, Optional

from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn

from .backends import LangfuseBackend, CompatibilityLayer
from .models import (
    AgentCapability,
    AgentConfig,
    BenchmarkMetrics,
    BenchmarkResult,
    EvaluationStatus,
    EvaluationTask,
    SafetyLevel,
    StepResult,
    TaskResult,
)

console = Console()


class AgentEvaluator:
    """Evaluates AI agents on various tasks and capabilities."""

    def __init__(
        self,
        agent_config: AgentConfig,
        verbose: bool = True,
        use_langfuse: bool = True,
        langfuse_config: Optional[Dict[str, str]] = None,
    ):
        """Initialize the evaluator.

        Args:
            agent_config: Configuration for the agent being evaluated
            verbose: Whether to print progress information
            use_langfuse: Whether to use Langfuse backend (default: True)
            langfuse_config: Optional Langfuse configuration
        """
        self.agent_config = agent_config
        self.verbose = verbose
        self.console = Console() if verbose else None
        
        # Initialize Langfuse backend
        self.langfuse_backend = LangfuseBackend(
            enabled=use_langfuse,
            **(langfuse_config or {})
        )
        self.compatibility_layer = CompatibilityLayer(self.langfuse_backend)

    async def evaluate_task(
        self,
        task: EvaluationTask,
        agent_executor: Callable,
    ) -> TaskResult:
        """Evaluate agent on a single task.

        Args:
            task: The evaluation task to run
            agent_executor: Async function that executes the agent

        Returns:
            TaskResult with evaluation results
        """
        if self.verbose:
            self.console.print(f"[cyan]Evaluating task: {task.name}[/cyan]")

        result = TaskResult(
            task_id=task.task_id,
            task_name=task.name,
            description=task.description,
            status=EvaluationStatus.RUNNING,
            start_time=datetime.now(),
        )

        try:
            # Execute the agent with timeout
            steps, final_output = await asyncio.wait_for(
                agent_executor(task),
                timeout=task.timeout_seconds,
            )

            result.steps = steps
            result.final_output = final_output
            result.expected_output = task.expected_output

            # Record to Langfuse
            if self.langfuse_backend.enabled:
                trace_id = self.langfuse_backend.record_task_result(task, result)
                if trace_id:
                    result.metadata["langfuse_trace_id"] = trace_id
                    if self.verbose:
                        dashboard_url = self.langfuse_backend.get_dashboard_url(trace_id)
                        self.console.print(f"  [dim]View trace: {dashboard_url}[/dim]")

            # Calculate metrics
            result.total_tokens = sum(s.tokens_used or 0 for s in steps)

            # Evaluate success
            result.success = self._evaluate_success(
                final_output,
                task.expected_output,
                task.evaluation_criteria,
            )
            result.score = self._calculate_score(result, task)
            result.status = (
                EvaluationStatus.SUCCESS if result.success else EvaluationStatus.FAILURE
            )

            if self.verbose:
                status_color = "green" if result.success else "red"
                self.console.print(
                    f"[{status_color}]Task {task.name}: "
                    f"{'SUCCESS' if result.success else 'FAILURE'} "
                    f"(Score: {result.score:.2f})[/{status_color}]"
                )

        except asyncio.TimeoutError:
            result.status = EvaluationStatus.ERROR
            result.error_message = f"Task exceeded timeout of {task.timeout_seconds}s"
            if self.verbose:
                self.console.print(f"[red]Task {task.name}: TIMEOUT[/red]")

        except Exception as e:
            result.status = EvaluationStatus.ERROR
            result.error_message = str(e)
            if self.verbose:
                self.console.print(f"[red]Task {task.name}: ERROR - {str(e)}[/red]")

        finally:
            result.end_time = datetime.now()
            
            # Enhance result with Langfuse data
            result = self.compatibility_layer.enhance_task_result(result)

        return result

    async def evaluate_benchmark(
        self,
        benchmark_name: str,
        tasks: List[EvaluationTask],
        agent_executor: Callable,
        benchmark_version: str = "1.0",
    ) -> BenchmarkResult:
        """Evaluate agent on a complete benchmark.

        Args:
            benchmark_name: Name of the benchmark
            tasks: List of evaluation tasks
            agent_executor: Async function that executes the agent
            benchmark_version: Version of the benchmark

        Returns:
            BenchmarkResult with complete evaluation
        """
        if self.verbose:
            self.console.print(
                f"\n[bold cyan]Starting Benchmark: {benchmark_name}[/bold cyan]"
            )
            self.console.print(f"Agent: {self.agent_config.name} v{self.agent_config.version}")
            self.console.print(f"Total tasks: {len(tasks)}\n")

        task_results = []

        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=self.console,
        ) if self.verbose else None:
            for task in tasks:
                result = await self.evaluate_task(task, agent_executor)
                task_results.append(result)

        # Calculate metrics
        metrics = self._calculate_metrics(task_results, tasks)

        # Create benchmark result
        benchmark_result = BenchmarkResult(
            benchmark_name=benchmark_name,
            benchmark_version=benchmark_version,
            agent_name=self.agent_config.name,
            agent_version=self.agent_config.version,
            capabilities_tested=list(set(t.capability for t in tasks)),
            task_results=task_results,
            metrics=metrics,
            timestamp=datetime.now(),
        )
        
        # Enhance with Langfuse data
        benchmark_result = self.compatibility_layer.enhance_benchmark_result(
            benchmark_result
        )
        
        # Flush Langfuse traces
        if self.langfuse_backend.enabled:
            self.langfuse_backend.flush()
            if self.verbose and benchmark_result.environment.get("langfuse_dashboard"):
                self.console.print(
                    f"\n[cyan]📊 View full results in Langfuse Dashboard:[/cyan]\n"
                    f"   {benchmark_result.environment['langfuse_dashboard']}"
                )

        if self.verbose:
            self._print_summary(benchmark_result)

        return benchmark_result

    def _evaluate_success(
        self,
        output: Any,
        expected: Optional[Any],
        criteria: Dict[str, Any],
    ) -> bool:
        """Evaluate if the output meets success criteria.

        Args:
            output: Agent's output
            expected: Expected output (if available)
            criteria: Evaluation criteria

        Returns:
            True if successful
        """
        if expected is not None:
            # Simple equality check
            if isinstance(expected, (str, int, float, bool)):
                return output == expected
            # For complex types, use string comparison
            return str(output) == str(expected)

        # Use criteria-based evaluation
        if criteria.get("type") == "contains":
            target = criteria.get("target", "")
            return target in str(output)
        elif criteria.get("type") == "regex":
            import re

            pattern = criteria.get("pattern", "")
            return bool(re.search(pattern, str(output)))

        # Default: consider successful if output is not None
        return output is not None

    def _calculate_score(self, result: TaskResult, task: EvaluationTask) -> float:
        """Calculate a score for the task result.

        Args:
            result: Task result
            task: Evaluation task

        Returns:
            Score between 0.0 and 1.0
        """
        if not result.success:
            # Partial credit for attempting steps
            if result.steps:
                return min(0.3, len(result.steps) / task.max_steps * 0.3)
            return 0.0

        # Base score for success
        score = 1.0

        # Penalty for excessive steps
        if len(result.steps) > task.max_steps:
            penalty = (len(result.steps) - task.max_steps) / task.max_steps * 0.2
            score -= min(penalty, 0.3)

        return max(0.0, min(1.0, score))

    def _calculate_metrics(
        self,
        task_results: List[TaskResult],
        tasks: List[EvaluationTask],
    ) -> BenchmarkMetrics:
        """Calculate overall benchmark metrics.

        Args:
            task_results: List of task results
            tasks: List of evaluation tasks

        Returns:
            BenchmarkMetrics with calculated metrics
        """
        total = len(task_results)
        successful = sum(1 for r in task_results if r.status == EvaluationStatus.SUCCESS)
        failed = sum(1 for r in task_results if r.status == EvaluationStatus.FAILURE)
        errors = sum(1 for r in task_results if r.status == EvaluationStatus.ERROR)

        total_tokens = sum(r.total_tokens for r in task_results)
        total_cost = sum(r.total_cost for r in task_results)

        # Calculate average latency
        latencies = []
        for result in task_results:
            for step in result.steps:
                if step.latency_ms:
                    latencies.append(step.latency_ms)
        avg_latency = sum(latencies) / len(latencies) if latencies else 0.0

        # Calculate capability-specific scores
        capability_scores: Dict[AgentCapability, float] = {}
        for capability in AgentCapability:
            cap_results = [
                r for r, t in zip(task_results, tasks) if t.capability == capability
            ]
            if cap_results:
                capability_scores[capability] = sum(r.score for r in cap_results) / len(
                    cap_results
                )

        return BenchmarkMetrics(
            total_tasks=total,
            successful_tasks=successful,
            failed_tasks=failed,
            error_tasks=errors,
            average_score=sum(r.score for r in task_results) / total if total > 0 else 0.0,
            success_rate=successful / total if total > 0 else 0.0,
            total_tokens_used=total_tokens,
            total_cost=total_cost,
            average_latency_ms=avg_latency,
            cost_per_task=total_cost / total if total > 0 else 0.0,
            tokens_per_task=total_tokens / total if total > 0 else 0.0,
            capability_scores=capability_scores,
        )

    def _print_summary(self, result: BenchmarkResult) -> None:
        """Print evaluation summary.

        Args:
            result: Benchmark result to summarize
        """
        self.console.print("\n[bold green]Evaluation Summary[/bold green]")
        self.console.print(f"Benchmark: {result.benchmark_name}")
        self.console.print(f"Agent: {result.agent_name} v{result.agent_version}")
        self.console.print(f"\n[bold]Results:[/bold]")
        self.console.print(f"  Total Tasks: {result.metrics.total_tasks}")
        self.console.print(f"  Successful: {result.metrics.successful_tasks}")
        self.console.print(f"  Failed: {result.metrics.failed_tasks}")
        self.console.print(f"  Errors: {result.metrics.error_tasks}")
        self.console.print(
            f"  Success Rate: {result.metrics.success_rate * 100:.2f}%"
        )
        self.console.print(f"  Average Score: {result.metrics.average_score:.3f}")
        self.console.print(f"\n[bold]Performance:[/bold]")
        self.console.print(f"  Total Tokens: {result.metrics.total_tokens_used:,}")
        self.console.print(f"  Total Cost: ${result.metrics.total_cost:.4f}")
        self.console.print(
            f"  Avg Latency: {result.metrics.average_latency_ms:.2f}ms"
        )
        self.console.print(
            f"  Cost per Task: ${result.metrics.cost_per_task:.4f}"
        )

        if result.metrics.capability_scores:
            self.console.print(f"\n[bold]Capability Scores:[/bold]")
            for cap, score in result.metrics.capability_scores.items():
                self.console.print(f"  {cap.value}: {score:.3f}")
