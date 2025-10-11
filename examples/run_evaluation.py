"""Example script to run agent evaluation."""

import asyncio
import os
from pathlib import Path

from dotenv import load_dotenv

from src.benchmarks import PlanningBenchmark, ReflectionBenchmark, ToolUseBenchmark
from src.evaluator import AgentEvaluator
from src.models import AgentCapability, AgentConfig
from src.reporter import EvaluationReporter
from examples.sample_agent import SampleAgent


async def main() -> None:
    """Run agent evaluation."""
    # Load environment variables
    load_dotenv()

    # Check for API key
    if not os.getenv("OPENAI_API_KEY"):
        print("Error: OPENAI_API_KEY environment variable is required")
        print("Please set it in your .env file or environment")
        return

    # Configure agent
    agent_config = AgentConfig(
        name="GPT-4 Sample Agent",
        version="1.0",
        model="gpt-4",
        provider="openai",
        temperature=0.7,
        capabilities=[
            AgentCapability.PLANNING,
            AgentCapability.TOOL_USE,
            AgentCapability.REFLECTION,
            AgentCapability.REASONING,
        ],
    )

    # Initialize agent
    agent = SampleAgent(model="gpt-4", temperature=0.7)

    # Initialize evaluator
    evaluator = AgentEvaluator(agent_config=agent_config, verbose=True)

    # Initialize reporter
    output_dir = os.getenv("EVAL_OUTPUT_DIR", "./evaluation_results")
    reporter = EvaluationReporter(output_dir=output_dir)

    # Get benchmark tasks
    print("\n=== Available Benchmarks ===")
    print("1. Planning Benchmark")
    print("2. Tool Use Benchmark")
    print("3. Reflection Benchmark")
    print("4. All Benchmarks")

    # For automated runs, use all benchmarks
    run_all = True

    benchmarks = []
    if run_all:
        benchmarks = [
            ("Planning Benchmark", PlanningBenchmark.get_tasks()),
            ("Tool Use Benchmark", ToolUseBenchmark.get_tasks()),
            ("Reflection Benchmark", ReflectionBenchmark.get_tasks()),
        ]
    else:
        # Interactive selection
        choice = input("\nSelect benchmark (1-4): ")
        if choice == "1":
            benchmarks = [("Planning Benchmark", PlanningBenchmark.get_tasks())]
        elif choice == "2":
            benchmarks = [("Tool Use Benchmark", ToolUseBenchmark.get_tasks())]
        elif choice == "3":
            benchmarks = [("Reflection Benchmark", ReflectionBenchmark.get_tasks())]
        else:
            benchmarks = [
                ("Planning Benchmark", PlanningBenchmark.get_tasks()),
                ("Tool Use Benchmark", ToolUseBenchmark.get_tasks()),
                ("Reflection Benchmark", ReflectionBenchmark.get_tasks()),
            ]

    # Run evaluations
    all_results = []

    for benchmark_name, tasks in benchmarks:
        print(f"\n{'='*60}")
        print(f"Running: {benchmark_name}")
        print(f"{'='*60}\n")

        # Run evaluation
        result = await evaluator.evaluate_benchmark(
            benchmark_name=benchmark_name,
            tasks=tasks,
            agent_executor=agent.execute_task,
            benchmark_version="1.0",
        )

        all_results.append(result)

        # Generate reports
        print("\nGenerating reports...")
        json_path = reporter.save_json(result)
        print(f"✓ JSON report saved: {json_path}")

        csv_path = reporter.save_csv(result)
        print(f"✓ CSV report saved: {csv_path}")

        md_path = reporter.generate_markdown_report(result)
        print(f"✓ Markdown report saved: {md_path}")

        html_path = reporter.generate_html_report(result)
        print(f"✓ HTML report saved: {html_path}")

    # Generate comparison report if multiple benchmarks
    if len(all_results) > 1:
        print("\nGenerating comparison report...")
        comparison_path = reporter.compare_results(all_results)
        print(f"✓ Comparison report saved: {comparison_path}")

    print("\n" + "=" * 60)
    print("Evaluation Complete!")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(main())
