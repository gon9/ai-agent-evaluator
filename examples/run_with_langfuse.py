"""Example script showing full Langfuse integration."""

import asyncio
import os

from dotenv import load_dotenv
from rich.console import Console

from examples.langfuse_agent import LangfuseAgent
from src.benchmarks import PlanningBenchmark, ReflectionBenchmark, ToolUseBenchmark
from src.evaluator import AgentEvaluator
from src.models import AgentCapability, AgentConfig
from src.reporter import EvaluationReporter

console = Console()


async def main() -> None:
    """Run evaluation with Langfuse backend."""
    # Load environment variables
    load_dotenv()

    # Check for required keys
    if not os.getenv("OPENAI_API_KEY"):
        console.print("[red]Error: OPENAI_API_KEY is required[/red]")
        return

    if not os.getenv("LANGFUSE_PUBLIC_KEY") or not os.getenv("LANGFUSE_SECRET_KEY"):
        console.print(
            "[yellow]Warning: Langfuse keys not found. "
            "Tracing will be disabled.[/yellow]"
        )
        use_langfuse = False
    else:
        use_langfuse = True

    console.print("\n[bold cyan]🚀 AI Agent Evaluation with Langfuse[/bold cyan]\n")

    # Configure agent
    agent_config = AgentConfig(
        name="GPT-4 Langfuse Agent",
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

    # Initialize agent with Langfuse decorators
    agent = LangfuseAgent(model="gpt-4", temperature=0.7)

    # Initialize evaluator with Langfuse backend
    evaluator = AgentEvaluator(
        agent_config=agent_config,
        verbose=True,
        use_langfuse=use_langfuse,
    )

    # Initialize reporter
    output_dir = os.getenv("EVAL_OUTPUT_DIR", "./evaluation_results")
    reporter = EvaluationReporter(output_dir=output_dir)

    # Select benchmarks
    console.print("[bold]Available Benchmarks:[/bold]")
    console.print("1. Planning Benchmark (5 tasks)")
    console.print("2. Tool Use Benchmark (6 tasks)")
    console.print("3. Reflection Benchmark (6 tasks)")
    console.print("4. All Benchmarks (17 tasks)")
    console.print()

    # For demo, run Planning Benchmark
    console.print("[cyan]Running: Planning Benchmark[/cyan]\n")

    benchmarks = [("Planning Benchmark", PlanningBenchmark.get_tasks())]

    all_results = []

    for benchmark_name, tasks in benchmarks:
        console.print(f"\n{'='*60}")
        console.print(f"[bold cyan]{benchmark_name}[/bold cyan]")
        console.print(f"{'='*60}\n")

        # Run evaluation
        result = await evaluator.evaluate_benchmark(
            benchmark_name=benchmark_name,
            tasks=tasks,
            agent_executor=agent.execute_task,
            benchmark_version="1.0",
        )

        all_results.append(result)

        # Generate reports
        console.print("\n[bold]Generating Reports...[/bold]")

        json_path = reporter.save_json(result)
        console.print(f"  [green]✓[/green] JSON: {json_path}")

        csv_path = reporter.save_csv(result)
        console.print(f"  [green]✓[/green] CSV: {csv_path}")

        md_path = reporter.generate_markdown_report(result)
        console.print(f"  [green]✓[/green] Markdown: {md_path}")

        html_path = reporter.generate_html_report(result)
        console.print(f"  [green]✓[/green] HTML: {html_path}")

        # Show Langfuse dashboard link
        if result.environment.get("langfuse_dashboard"):
            console.print(
                f"\n[bold cyan]📊 Langfuse Dashboard:[/bold cyan]\n"
                f"   {result.environment['langfuse_dashboard']}"
            )

    # Summary
    console.print("\n" + "=" * 60)
    console.print("[bold green]✅ Evaluation Complete![/bold green]")
    console.print("=" * 60)

    if use_langfuse:
        langfuse_host = os.getenv("LANGFUSE_HOST", "http://localhost:3000")
        console.print(
            f"\n[cyan]View detailed traces and analytics:[/cyan]\n"
            f"  {langfuse_host}\n"
        )
        console.print("[dim]Features available in Langfuse:[/dim]")
        console.print("  • Real-time trace visualization")
        console.print("  • Cost tracking and analysis")
        console.print("  • Performance metrics")
        console.print("  • LLM-as-a-Judge evaluations")
        console.print("  • Dataset management")


if __name__ == "__main__":
    asyncio.run(main())
