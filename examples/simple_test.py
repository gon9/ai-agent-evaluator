"""Simple test script to verify the agent evaluation system works."""

import asyncio
import os
from typing import Any, List, Tuple

from src.models import (
    AgentCapability,
    AgentConfig,
    EvaluationTask,
    StepResult,
)
from src.evaluator import AgentEvaluator
from src.reporter import EvaluationReporter


class MockAgent:
    """Mock agent for testing without API calls."""

    async def execute_task(
        self, task: EvaluationTask
    ) -> Tuple[List[StepResult], Any]:
        """Execute a task with mock responses.

        Args:
            task: The evaluation task

        Returns:
            Tuple of (steps, final_output)
        """
        print(f"\n🤖 Mock Agent executing: {task.name}")
        print(f"   Description: {task.description}")
        print(f"   Difficulty: {task.difficulty}")

        steps = []

        # Step 1: Understanding the task
        step1 = StepResult(
            step_number=1,
            action="understand_task",
            input_data={"task": task.description},
            output="I understand the task. Let me break it down.",
            success=True,
            tokens_used=50,
            latency_ms=100.0,
        )
        steps.append(step1)

        # Step 2: Planning
        step2 = StepResult(
            step_number=2,
            action="create_plan",
            input_data={"previous": step1.output},
            output="Here's my plan: 1) Analyze 2) Execute 3) Verify",
            success=True,
            tokens_used=75,
            latency_ms=150.0,
        )
        steps.append(step2)

        # Step 3: Execution
        final_output = f"Task completed: {task.description[:50]}..."
        step3 = StepResult(
            step_number=3,
            action="execute_plan",
            input_data={"plan": step2.output},
            output=final_output,
            success=True,
            tokens_used=100,
            latency_ms=200.0,
        )
        steps.append(step3)

        print(f"   ✓ Completed in {len(steps)} steps")

        return steps, final_output


async def main():
    """Run a simple test evaluation."""
    print("=" * 70)
    print("🚀 AI Agent Evaluator - Simple Test Run")
    print("=" * 70)

    # Configure mock agent
    agent_config = AgentConfig(
        name="Mock Test Agent",
        version="1.0.0",
        model="mock-model",
        provider="test",
        temperature=0.7,
        capabilities=[
            AgentCapability.PLANNING,
            AgentCapability.REASONING,
        ],
    )

    print("\n📋 Agent Configuration:")
    print(f"   Name: {agent_config.name}")
    print(f"   Model: {agent_config.model}")
    print(f"   Capabilities: {[c.value for c in agent_config.capabilities]}")

    # Create mock agent
    agent = MockAgent()

    # Initialize evaluator (Langfuse disabled for simple test)
    print("\n⚙️  Initializing Evaluator (Langfuse disabled)...")
    evaluator = AgentEvaluator(
        agent_config=agent_config,
        verbose=True,
        use_langfuse=False,  # Disable Langfuse for simple test
    )

    # Create simple test tasks
    test_tasks = [
        EvaluationTask(
            task_id="test_001",
            name="Simple Planning Task",
            description="Create a plan to organize a small project",
            capability=AgentCapability.PLANNING,
            difficulty="easy",
            input_data={"project": "Website redesign"},
            expected_output=None,
            max_steps=5,
            timeout_seconds=30,
        ),
        EvaluationTask(
            task_id="test_002",
            name="Simple Reasoning Task",
            description="Solve a basic logical problem",
            capability=AgentCapability.REASONING,
            difficulty="easy",
            input_data={"problem": "If A>B and B>C, what is the relationship between A and C?"},
            expected_output=None,
            max_steps=3,
            timeout_seconds=20,
        ),
    ]

    print(f"\n📝 Running {len(test_tasks)} test tasks...")
    print("-" * 70)

    # Run evaluation
    result = await evaluator.evaluate_benchmark(
        benchmark_name="Simple Test Benchmark",
        tasks=test_tasks,
        agent_executor=agent.execute_task,
        benchmark_version="1.0.0",
    )

    # Display results
    print("\n" + "=" * 70)
    print("📊 Evaluation Results")
    print("=" * 70)
    print(f"\n✅ Success Rate: {result.metrics.success_rate * 100:.1f}%")
    print(f"📈 Average Score: {result.metrics.average_score:.3f}")
    print(f"🔢 Total Tasks: {result.metrics.total_tasks}")
    print(f"✓  Successful: {result.metrics.successful_tasks}")
    print(f"✗  Failed: {result.metrics.failed_tasks}")
    print(f"💰 Total Cost: ${result.metrics.total_cost:.4f}")
    print(f"🎯 Total Tokens: {result.metrics.total_tokens_used}")
    print(f"⏱️  Average Latency: {result.metrics.average_latency_ms:.2f}ms")

    # Task-by-task results
    print("\n📋 Task Results:")
    for i, task_result in enumerate(result.task_results, 1):
        status_icon = "✅" if task_result.success else "❌"
        print(f"\n{i}. {status_icon} {task_result.task_name}")
        print(f"   Score: {task_result.score:.3f}")
        print(f"   Steps: {len(task_result.steps)}")
        print(f"   Tokens: {task_result.total_tokens}")
        duration = (task_result.end_time - task_result.start_time).total_seconds() * 1000
        print(f"   Time: {duration:.0f}ms")
        if task_result.error_message:
            print(f"   Error: {task_result.error_message}")

    # Generate reports
    print("\n" + "=" * 70)
    print("📄 Generating Reports...")
    print("=" * 70)

    reporter = EvaluationReporter(output_dir="./evaluation_results")

    json_path = reporter.save_json(result)
    print(f"\n✓ JSON Report: {json_path}")

    csv_path = reporter.save_csv(result)
    print(f"✓ CSV Report: {csv_path}")

    md_path = reporter.generate_markdown_report(result)
    print(f"✓ Markdown Report: {md_path}")

    html_path = reporter.generate_html_report(result)
    print(f"✓ HTML Report: {html_path}")

    print("\n" + "=" * 70)
    print("✅ Test Complete!")
    print("=" * 70)
    print("\n💡 Next Steps:")
    print("   1. Check the generated reports in ./evaluation_results/")
    print("   2. Try with real LLM: Set OPENAI_API_KEY in .env")
    print("   3. Enable Langfuse: Run ./scripts/setup_langfuse.sh")
    print("   4. Run full evaluation: python examples/run_evaluation.py")


if __name__ == "__main__":
    asyncio.run(main())
