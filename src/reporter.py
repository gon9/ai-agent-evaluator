"""Report generation for evaluation results."""

import json
from datetime import datetime
from pathlib import Path
from typing import List, Optional

import pandas as pd
from jinja2 import Environment, FileSystemLoader, Template

from .models import BenchmarkResult, TaskResult


class EvaluationReporter:
    """Generates reports from evaluation results."""

    def __init__(self, output_dir: str = "./evaluation_results"):
        """Initialize the reporter.

        Args:
            output_dir: Directory to save reports
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def save_json(self, result: BenchmarkResult, filename: Optional[str] = None) -> Path:
        """Save evaluation result as JSON.

        Args:
            result: Benchmark result to save
            filename: Optional filename (auto-generated if not provided)

        Returns:
            Path to saved file
        """
        if filename is None:
            timestamp = result.timestamp.strftime("%Y%m%d_%H%M%S")
            filename = f"{result.benchmark_name}_{result.agent_name}_{timestamp}.json"

        filepath = self.output_dir / filename

        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(result.model_dump(), f, indent=2, default=str)

        return filepath

    def save_csv(self, result: BenchmarkResult, filename: Optional[str] = None) -> Path:
        """Save task results as CSV.

        Args:
            result: Benchmark result to save
            filename: Optional filename (auto-generated if not provided)

        Returns:
            Path to saved file
        """
        if filename is None:
            timestamp = result.timestamp.strftime("%Y%m%d_%H%M%S")
            filename = f"{result.benchmark_name}_{result.agent_name}_{timestamp}.csv"

        filepath = self.output_dir / filename

        # Convert task results to DataFrame
        data = []
        for task in result.task_results:
            data.append(
                {
                    "task_id": task.task_id,
                    "task_name": task.task_name,
                    "status": task.status.value,
                    "success": task.success,
                    "score": task.score,
                    "steps": len(task.steps),
                    "tokens": task.total_tokens,
                    "cost": task.total_cost,
                    "duration_s": task.duration_seconds,
                    "error": task.error_message or "",
                }
            )

        df = pd.DataFrame(data)
        df.to_csv(filepath, index=False)

        return filepath

    def generate_html_report(
        self, result: BenchmarkResult, filename: Optional[str] = None
    ) -> Path:
        """Generate HTML report.

        Args:
            result: Benchmark result to report
            filename: Optional filename (auto-generated if not provided)

        Returns:
            Path to saved file
        """
        if filename is None:
            timestamp = result.timestamp.strftime("%Y%m%d_%H%M%S")
            filename = f"{result.benchmark_name}_{result.agent_name}_{timestamp}.html"

        filepath = self.output_dir / filename

        html_template = self._get_html_template()
        html_content = html_template.render(result=result, datetime=datetime)

        with open(filepath, "w", encoding="utf-8") as f:
            f.write(html_content)

        return filepath

    def generate_markdown_report(
        self, result: BenchmarkResult, filename: Optional[str] = None
    ) -> Path:
        """Generate Markdown report.

        Args:
            result: Benchmark result to report
            filename: Optional filename (auto-generated if not provided)

        Returns:
            Path to saved file
        """
        if filename is None:
            timestamp = result.timestamp.strftime("%Y%m%d_%H%M%S")
            filename = f"{result.benchmark_name}_{result.agent_name}_{timestamp}.md"

        filepath = self.output_dir / filename

        md_content = self._generate_markdown_content(result)

        with open(filepath, "w", encoding="utf-8") as f:
            f.write(md_content)

        return filepath

    def compare_results(
        self, results: List[BenchmarkResult], output_filename: str = "comparison.html"
    ) -> Path:
        """Generate comparison report for multiple results.

        Args:
            results: List of benchmark results to compare
            output_filename: Output filename

        Returns:
            Path to saved file
        """
        filepath = self.output_dir / output_filename

        # Create comparison DataFrame
        comparison_data = []
        for result in results:
            comparison_data.append(
                {
                    "Agent": f"{result.agent_name} v{result.agent_version}",
                    "Benchmark": result.benchmark_name,
                    "Success Rate": f"{result.metrics.success_rate * 100:.2f}%",
                    "Avg Score": f"{result.metrics.average_score:.3f}",
                    "Total Tasks": result.metrics.total_tasks,
                    "Successful": result.metrics.successful_tasks,
                    "Failed": result.metrics.failed_tasks,
                    "Total Tokens": f"{result.metrics.total_tokens_used:,}",
                    "Total Cost": f"${result.metrics.total_cost:.4f}",
                    "Cost/Task": f"${result.metrics.cost_per_task:.4f}",
                    "Timestamp": result.timestamp.strftime("%Y-%m-%d %H:%M:%S"),
                }
            )

        df = pd.DataFrame(comparison_data)
        html = df.to_html(index=False, classes="comparison-table")

        html_content = f"""
<!DOCTYPE html>
<html>
<head>
    <title>Benchmark Comparison Report</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 40px; }}
        h1 {{ color: #333; }}
        .comparison-table {{ 
            border-collapse: collapse; 
            width: 100%; 
            margin-top: 20px;
        }}
        .comparison-table th {{
            background-color: #4CAF50;
            color: white;
            padding: 12px;
            text-align: left;
        }}
        .comparison-table td {{
            border: 1px solid #ddd;
            padding: 8px;
        }}
        .comparison-table tr:nth-child(even) {{
            background-color: #f2f2f2;
        }}
    </style>
</head>
<body>
    <h1>Benchmark Comparison Report</h1>
    <p>Generated: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}</p>
    {html}
</body>
</html>
"""

        with open(filepath, "w", encoding="utf-8") as f:
            f.write(html_content)

        return filepath

    def _generate_markdown_content(self, result: BenchmarkResult) -> str:
        """Generate markdown report content.

        Args:
            result: Benchmark result

        Returns:
            Markdown content as string
        """
        md = f"""# Evaluation Report: {result.benchmark_name}

**Agent:** {result.agent_name} v{result.agent_version}  
**Benchmark Version:** {result.benchmark_version}  
**Timestamp:** {result.timestamp.strftime("%Y-%m-%d %H:%M:%S")}

## Summary

| Metric | Value |
|--------|-------|
| Total Tasks | {result.metrics.total_tasks} |
| Successful | {result.metrics.successful_tasks} |
| Failed | {result.metrics.failed_tasks} |
| Errors | {result.metrics.error_tasks} |
| Success Rate | {result.metrics.success_rate * 100:.2f}% |
| Average Score | {result.metrics.average_score:.3f} |

## Performance Metrics

| Metric | Value |
|--------|-------|
| Total Tokens Used | {result.metrics.total_tokens_used:,} |
| Total Cost | ${result.metrics.total_cost:.4f} |
| Average Latency | {result.metrics.average_latency_ms:.2f}ms |
| Cost per Task | ${result.metrics.cost_per_task:.4f} |
| Tokens per Task | {result.metrics.tokens_per_task:.1f} |

## Capability Scores

| Capability | Score |
|------------|-------|
"""

        for capability, score in result.metrics.capability_scores.items():
            md += f"| {capability.value} | {score:.3f} |\n"

        md += "\n## Task Results\n\n"

        for task in result.task_results:
            status_emoji = "✅" if task.success else "❌"
            md += f"""
### {status_emoji} {task.task_name}

- **Status:** {task.status.value}
- **Score:** {task.score:.3f}
- **Steps:** {len(task.steps)}
- **Duration:** {task.duration_seconds:.2f}s
- **Tokens:** {task.total_tokens}
"""
            if task.error_message:
                md += f"- **Error:** {task.error_message}\n"

            md += "\n"

        return md

    def _get_html_template(self) -> Template:
        """Get HTML template for reports.

        Returns:
            Jinja2 template
        """
        template_str = """
<!DOCTYPE html>
<html>
<head>
    <title>{{ result.benchmark_name }} - Evaluation Report</title>
    <style>
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            margin: 0;
            padding: 0;
            background-color: #f5f5f5;
        }
        .container {
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
            background-color: white;
        }
        h1 {
            color: #2c3e50;
            border-bottom: 3px solid #3498db;
            padding-bottom: 10px;
        }
        h2 {
            color: #34495e;
            margin-top: 30px;
        }
        .summary-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 20px;
            margin: 20px 0;
        }
        .metric-card {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 20px;
            border-radius: 8px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        }
        .metric-card h3 {
            margin: 0 0 10px 0;
            font-size: 14px;
            opacity: 0.9;
        }
        .metric-card .value {
            font-size: 32px;
            font-weight: bold;
        }
        table {
            width: 100%;
            border-collapse: collapse;
            margin: 20px 0;
        }
        th {
            background-color: #3498db;
            color: white;
            padding: 12px;
            text-align: left;
        }
        td {
            padding: 10px;
            border-bottom: 1px solid #ddd;
        }
        tr:hover {
            background-color: #f5f5f5;
        }
        .success {
            color: #27ae60;
            font-weight: bold;
        }
        .failure {
            color: #e74c3c;
            font-weight: bold;
        }
        .timestamp {
            color: #7f8c8d;
            font-size: 14px;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>📊 {{ result.benchmark_name }} - Evaluation Report</h1>
        
        <div class="timestamp">
            Generated: {{ datetime.now().strftime("%Y-%m-%d %H:%M:%S") }}
        </div>

        <h2>Agent Information</h2>
        <p><strong>Name:</strong> {{ result.agent_name }}</p>
        <p><strong>Version:</strong> {{ result.agent_version }}</p>
        <p><strong>Benchmark Version:</strong> {{ result.benchmark_version }}</p>

        <h2>Summary</h2>
        <div class="summary-grid">
            <div class="metric-card">
                <h3>Success Rate</h3>
                <div class="value">{{ "%.1f"|format(result.metrics.success_rate * 100) }}%</div>
            </div>
            <div class="metric-card">
                <h3>Average Score</h3>
                <div class="value">{{ "%.3f"|format(result.metrics.average_score) }}</div>
            </div>
            <div class="metric-card">
                <h3>Total Cost</h3>
                <div class="value">${{ "%.4f"|format(result.metrics.total_cost) }}</div>
            </div>
            <div class="metric-card">
                <h3>Avg Latency</h3>
                <div class="value">{{ "%.0f"|format(result.metrics.average_latency_ms) }}ms</div>
            </div>
        </div>

        <h2>Task Results</h2>
        <table>
            <thead>
                <tr>
                    <th>Task</th>
                    <th>Status</th>
                    <th>Score</th>
                    <th>Steps</th>
                    <th>Tokens</th>
                    <th>Duration</th>
                </tr>
            </thead>
            <tbody>
                {% for task in result.task_results %}
                <tr>
                    <td>{{ task.task_name }}</td>
                    <td class="{{ 'success' if task.success else 'failure' }}">
                        {{ task.status.value }}
                    </td>
                    <td>{{ "%.3f"|format(task.score) }}</td>
                    <td>{{ task.steps|length }}</td>
                    <td>{{ task.total_tokens }}</td>
                    <td>{{ "%.2f"|format(task.duration_seconds or 0) }}s</td>
                </tr>
                {% endfor %}
            </tbody>
        </table>

        <h2>Capability Scores</h2>
        <table>
            <thead>
                <tr>
                    <th>Capability</th>
                    <th>Score</th>
                </tr>
            </thead>
            <tbody>
                {% for capability, score in result.metrics.capability_scores.items() %}
                <tr>
                    <td>{{ capability.value }}</td>
                    <td>{{ "%.3f"|format(score) }}</td>
                </tr>
                {% endfor %}
            </tbody>
        </table>
    </div>
</body>
</html>
"""
        return Template(template_str)
