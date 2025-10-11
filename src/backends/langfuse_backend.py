"""Langfuse backend for tracing and evaluation."""

import os
from datetime import datetime
from typing import Any, Dict, List, Optional

try:
    from langfuse import Langfuse, observe
    LANGFUSE_AVAILABLE = True
except ImportError:
    # Langfuse not available
    LANGFUSE_AVAILABLE = False
    Langfuse = None
    observe = None

from rich.console import Console

from ..models import AgentConfig, EvaluationTask, StepResult, TaskResult

console = Console()


class LangfuseBackend:
    """Langfuse backend for automatic tracing and evaluation."""

    def __init__(
        self,
        public_key: Optional[str] = None,
        secret_key: Optional[str] = None,
        host: Optional[str] = None,
        enabled: bool = True,
    ):
        """Initialize Langfuse backend.

        Args:
            public_key: Langfuse public key (defaults to LANGFUSE_PUBLIC_KEY env var)
            secret_key: Langfuse secret key (defaults to LANGFUSE_SECRET_KEY env var)
            host: Langfuse host URL (defaults to LANGFUSE_HOST env var)
            enabled: Whether to enable Langfuse tracing
        """
        self.enabled = enabled

        if not enabled:
            console.print("[yellow]⚠ Langfuse backend is disabled[/yellow]")
            return

        # Get credentials from environment or parameters
        self.public_key = public_key or os.getenv("LANGFUSE_PUBLIC_KEY")
        self.secret_key = secret_key or os.getenv("LANGFUSE_SECRET_KEY")
        self.host = host or os.getenv("LANGFUSE_HOST", "http://localhost:3000")

        if not self.public_key or not self.secret_key:
            console.print(
                "[yellow]⚠ Langfuse credentials not found. "
                "Tracing will be disabled.[/yellow]"
            )
            self.enabled = False
            return

        try:
            # Initialize Langfuse client
            self.client = Langfuse(
                public_key=self.public_key,
                secret_key=self.secret_key,
                host=self.host,
            )

            # Verify connection
            if self.client.auth_check():
                console.print("[green]✓ Connected to Langfuse[/green]")
                console.print(f"  Host: {self.host}")
            else:
                console.print("[red]✗ Langfuse authentication failed[/red]")
                self.enabled = False

        except Exception as e:
            console.print(f"[red]✗ Failed to initialize Langfuse: {e}[/red]")
            self.enabled = False

    def create_trace(
        self,
        name: str,
        metadata: Optional[Dict[str, Any]] = None,
        tags: Optional[List[str]] = None,
        user_id: Optional[str] = None,
        session_id: Optional[str] = None,
    ) -> Optional[str]:
        """Create a new trace.

        Args:
            name: Trace name
            metadata: Additional metadata
            tags: Tags for the trace
            user_id: User identifier
            session_id: Session identifier

        Returns:
            Trace ID or None if disabled
        """
        if not self.enabled:
            return None

        trace = self.client.trace(
            name=name,
            metadata=metadata or {},
            tags=tags or [],
            user_id=user_id,
            session_id=session_id,
        )

        return trace.id

    def create_generation(
        self,
        trace_id: str,
        name: str,
        model: str,
        input_data: Any,
        output: Any,
        metadata: Optional[Dict[str, Any]] = None,
        usage: Optional[Dict[str, int]] = None,
        latency_ms: Optional[float] = None,
    ) -> Optional[str]:
        """Create a generation event (LLM call).

        Args:
            trace_id: Parent trace ID
            name: Generation name
            model: Model name
            input_data: Input to the model
            output: Output from the model
            metadata: Additional metadata
            usage: Token usage info
            latency_ms: Latency in milliseconds

        Returns:
            Generation ID or None if disabled
        """
        if not self.enabled:
            return None

        start_time = datetime.now()
        if latency_ms:
            # Calculate start time from latency
            from datetime import timedelta

            start_time = datetime.now() - timedelta(milliseconds=latency_ms)

        generation = self.client.generation(
            trace_id=trace_id,
            name=name,
            model=model,
            input=input_data,
            output=output,
            metadata=metadata or {},
            usage=usage,
            start_time=start_time,
            end_time=datetime.now(),
        )

        return generation.id

    def create_span(
        self,
        trace_id: str,
        name: str,
        input_data: Optional[Any] = None,
        output: Optional[Any] = None,
        metadata: Optional[Dict[str, Any]] = None,
        level: str = "DEFAULT",
    ) -> Optional[str]:
        """Create a span (generic event).

        Args:
            trace_id: Parent trace ID
            name: Span name
            input_data: Input data
            output: Output data
            metadata: Additional metadata
            level: Log level

        Returns:
            Span ID or None if disabled
        """
        if not self.enabled:
            return None

        span = self.client.span(
            trace_id=trace_id,
            name=name,
            input=input_data,
            output=output,
            metadata=metadata or {},
            level=level,
        )

        return span.id

    def score_trace(
        self,
        trace_id: str,
        name: str,
        value: float,
        comment: Optional[str] = None,
        data_type: str = "NUMERIC",
    ) -> None:
        """Add a score to a trace.

        Args:
            trace_id: Trace ID to score
            name: Score name
            value: Score value
            comment: Optional comment
            data_type: Type of score (NUMERIC, BOOLEAN, CATEGORICAL)
        """
        if not self.enabled:
            return

        self.client.score(
            trace_id=trace_id,
            name=name,
            value=value,
            comment=comment,
            data_type=data_type,
        )

    def record_task_result(
        self, task: EvaluationTask, result: TaskResult
    ) -> Optional[str]:
        """Record a complete task result to Langfuse.

        Args:
            task: Evaluation task
            result: Task result

        Returns:
            Trace ID or None if disabled
        """
        if not self.enabled:
            return None

        # Create main trace for the task
        trace_id = self.create_trace(
            name=f"Task: {task.name}",
            metadata={
                "task_id": task.task_id,
                "capability": task.capability.value,
                "difficulty": task.difficulty,
                "description": task.description,
                "max_steps": task.max_steps,
            },
            tags=[task.capability.value, task.difficulty],
        )

        # Record each step as generation or span
        for step in result.steps:
            if step.tokens_used:
                # This is an LLM call - record as generation
                self.create_generation(
                    trace_id=trace_id,
                    name=step.action,
                    model="unknown",  # Will be enriched from metadata
                    input_data=step.input_data,
                    output=step.output,
                    metadata=step.metadata,
                    usage={
                        "total": step.tokens_used,
                    }
                    if step.tokens_used
                    else None,
                    latency_ms=step.latency_ms,
                )
            else:
                # Generic step - record as span
                self.create_span(
                    trace_id=trace_id,
                    name=step.action,
                    input_data=step.input_data,
                    output=step.output,
                    metadata=step.metadata,
                    level="ERROR" if not step.success else "DEFAULT",
                )

        # Add scores
        self.score_trace(
            trace_id=trace_id,
            name="task_success",
            value=1.0 if result.success else 0.0,
            comment=result.error_message,
            data_type="BOOLEAN",
        )

        self.score_trace(
            trace_id=trace_id,
            name="task_score",
            value=result.score,
            comment=f"Score: {result.score:.3f}",
        )

        if result.total_cost > 0:
            self.score_trace(
                trace_id=trace_id,
                name="cost_usd",
                value=result.total_cost,
                comment=f"${result.total_cost:.4f}",
            )

        return trace_id

    def get_dashboard_url(self, trace_id: Optional[str] = None) -> str:
        """Get dashboard URL.

        Args:
            trace_id: Optional trace ID for direct link

        Returns:
            Dashboard URL
        """
        if trace_id:
            return f"{self.host}/trace/{trace_id}"
        return f"{self.host}"

    def flush(self) -> None:
        """Flush pending traces to Langfuse."""
        if self.enabled and hasattr(self.client, "flush"):
            self.client.flush()
