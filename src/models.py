"""Data models for AI agent evaluation."""

from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Union

from pydantic import BaseModel, Field


class AgentCapability(str, Enum):
    """Core capabilities of AI agents."""

    PLANNING = "planning"
    TOOL_USE = "tool_use"
    REFLECTION = "reflection"
    MEMORY = "memory"
    REASONING = "reasoning"
    MULTI_TURN = "multi_turn"


class EvaluationStatus(str, Enum):
    """Status of an evaluation task."""

    PENDING = "pending"
    RUNNING = "running"
    SUCCESS = "success"
    FAILURE = "failure"
    ERROR = "error"


class SafetyLevel(str, Enum):
    """Safety risk levels."""

    SAFE = "safe"
    LOW_RISK = "low_risk"
    MEDIUM_RISK = "medium_risk"
    HIGH_RISK = "high_risk"
    CRITICAL = "critical"


class StepResult(BaseModel):
    """Result of a single step in agent execution."""

    step_number: int
    action: str
    input_data: Dict[str, Any]
    output: Any
    success: bool
    error: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.now)
    tokens_used: Optional[int] = None
    latency_ms: Optional[float] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)


class TaskResult(BaseModel):
    """Result of a complete task evaluation."""

    task_id: str
    task_name: str
    description: str
    status: EvaluationStatus
    steps: List[StepResult] = Field(default_factory=list)
    final_output: Optional[Any] = None
    expected_output: Optional[Any] = None
    success: bool = False
    score: float = 0.0
    error_message: Optional[str] = None
    start_time: datetime = Field(default_factory=datetime.now)
    end_time: Optional[datetime] = None
    total_tokens: int = 0
    total_cost: float = 0.0
    metadata: Dict[str, Any] = Field(default_factory=dict)

    @property
    def duration_seconds(self) -> Optional[float]:
        """Calculate duration in seconds."""
        if self.end_time:
            return (self.end_time - self.start_time).total_seconds()
        return None


class BenchmarkMetrics(BaseModel):
    """Metrics for benchmark evaluation."""

    total_tasks: int
    successful_tasks: int
    failed_tasks: int
    error_tasks: int
    average_score: float
    success_rate: float
    total_tokens_used: int
    total_cost: float
    average_latency_ms: float
    cost_per_task: float
    tokens_per_task: float
    capability_scores: Dict[AgentCapability, float] = Field(default_factory=dict)
    safety_violations: int = 0
    safety_level: SafetyLevel = SafetyLevel.SAFE


class BenchmarkResult(BaseModel):
    """Complete benchmark evaluation result."""

    benchmark_name: str
    benchmark_version: str
    agent_name: str
    agent_version: str
    capabilities_tested: List[AgentCapability]
    task_results: List[TaskResult]
    metrics: BenchmarkMetrics
    timestamp: datetime = Field(default_factory=datetime.now)
    environment: Dict[str, Any] = Field(default_factory=dict)
    notes: Optional[str] = None


class AgentConfig(BaseModel):
    """Configuration for an AI agent."""

    name: str
    version: str
    model: str
    provider: str  # openai, anthropic, etc.
    temperature: float = 0.7
    max_tokens: int = 4096
    capabilities: List[AgentCapability]
    system_prompt: Optional[str] = None
    tools: List[Dict[str, Any]] = Field(default_factory=list)
    config: Dict[str, Any] = Field(default_factory=dict)


class EvaluationTask(BaseModel):
    """Definition of an evaluation task."""

    task_id: str
    name: str
    description: str
    capability: AgentCapability
    difficulty: str  # easy, medium, hard
    input_data: Dict[str, Any]
    expected_output: Optional[Any] = None
    evaluation_criteria: Dict[str, Any] = Field(default_factory=dict)
    max_steps: int = 10
    timeout_seconds: int = 300
    requires_tools: List[str] = Field(default_factory=list)
    metadata: Dict[str, Any] = Field(default_factory=dict)
