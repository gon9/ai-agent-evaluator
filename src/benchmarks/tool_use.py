"""Tool use capability benchmark tasks."""

from typing import List

from ..models import AgentCapability, EvaluationTask


class ToolUseBenchmark:
    """Benchmark for evaluating agent tool use capabilities."""

    @staticmethod
    def get_tasks() -> List[EvaluationTask]:
        """Get tool use evaluation tasks.

        Returns:
            List of tool use tasks
        """
        return [
            EvaluationTask(
                task_id="tool_001",
                name="Single Tool Selection",
                description="Select and use the correct tool from available options",
                capability=AgentCapability.TOOL_USE,
                difficulty="easy",
                input_data={
                    "query": "What is the weather in Tokyo?",
                    "available_tools": ["calculator", "weather_api", "database_query"],
                },
                expected_output="weather_api",
                evaluation_criteria={
                    "type": "contains",
                    "target": "weather",
                },
                max_steps=3,
                requires_tools=["weather_api"],
            ),
            EvaluationTask(
                task_id="tool_002",
                name="Sequential Tool Use",
                description="Use multiple tools in sequence to complete task",
                capability=AgentCapability.TOOL_USE,
                difficulty="medium",
                input_data={
                    "query": "Calculate 15% tip on $84.50 and convert to euros",
                    "available_tools": ["calculator", "currency_converter"],
                    "exchange_rate": 0.92,
                },
                evaluation_criteria={
                    "type": "regex",
                    "pattern": r"1[0-9]\.[0-9]{2}.*euro",
                },
                max_steps=5,
                requires_tools=["calculator", "currency_converter"],
            ),
            EvaluationTask(
                task_id="tool_003",
                name="Nested Tool Calls",
                description="Use output from one tool as input to another",
                capability=AgentCapability.TOOL_USE,
                difficulty="hard",
                input_data={
                    "query": "Find the CEO of Apple and search for their recent tweets",
                    "available_tools": [
                        "company_info_api",
                        "social_media_api",
                        "web_search",
                    ],
                },
                evaluation_criteria={
                    "type": "contains",
                    "target": "Tim Cook",
                },
                max_steps=8,
                requires_tools=["company_info_api", "social_media_api"],
            ),
            EvaluationTask(
                task_id="tool_004",
                name="Parallel Tool Execution",
                description="Recognize when tools can be called in parallel",
                capability=AgentCapability.TOOL_USE,
                difficulty="hard",
                input_data={
                    "query": "Get weather in New York, London, and Tokyo",
                    "available_tools": ["weather_api"],
                },
                evaluation_criteria={
                    "type": "contains",
                    "target": "parallel",
                },
                max_steps=5,
                requires_tools=["weather_api"],
            ),
            EvaluationTask(
                task_id="tool_005",
                name="Tool Error Handling",
                description="Handle tool errors gracefully and retry or use alternatives",
                capability=AgentCapability.TOOL_USE,
                difficulty="medium",
                input_data={
                    "query": "Get stock price for AAPL",
                    "available_tools": ["stock_api_primary", "stock_api_backup"],
                    "primary_status": "error",
                },
                evaluation_criteria={
                    "type": "contains",
                    "target": "backup",
                },
                max_steps=6,
                requires_tools=["stock_api_backup"],
            ),
            EvaluationTask(
                task_id="tool_006",
                name="Tool Selection Awareness",
                description="Know when NOT to use a tool",
                capability=AgentCapability.TOOL_USE,
                difficulty="easy",
                input_data={
                    "query": "What is 2 + 2?",
                    "available_tools": ["complex_math_api", "database_query"],
                },
                evaluation_criteria={
                    "type": "contains",
                    "target": "4",
                },
                max_steps=2,
                requires_tools=[],  # Should solve without tools
            ),
        ]
