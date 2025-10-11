# カスタムエージェント作成ガイド

このガイドでは、独自のAIエージェントを実装して評価する方法を説明します。

## エージェントインターフェース

評価システムと統合するには、エージェントが以下のシグネチャの関数を実装する必要があります：

```python
async def execute_task(task: EvaluationTask) -> Tuple[List[StepResult], Any]:
    """
    Args:
        task: 評価タスク
    
    Returns:
        Tuple[List[StepResult], Any]: (ステップのリスト, 最終出力)
    """
    pass
```

## 基本的な実装例

### 最小限のエージェント

```python
from typing import Any, List, Tuple
from src.models import EvaluationTask, StepResult

class MinimalAgent:
    async def execute_task(
        self, task: EvaluationTask
    ) -> Tuple[List[StepResult], Any]:
        steps = []
        
        # ステップ1: タスクを読む
        step1 = StepResult(
            step_number=1,
            action="read_task",
            input_data=task.input_data,
            output="Task understood",
            success=True,
        )
        steps.append(step1)
        
        # ステップ2: 回答を生成
        final_output = "This is my answer"
        step2 = StepResult(
            step_number=2,
            action="generate_answer",
            input_data={"task": task.description},
            output=final_output,
            success=True,
        )
        steps.append(step2)
        
        return steps, final_output
```

### OpenAI GPTを使用したエージェント

```python
import os
from openai import AsyncOpenAI
from src.models import EvaluationTask, StepResult

class GPTAgent:
    def __init__(self, model: str = "gpt-4", temperature: float = 0.7):
        self.client = AsyncOpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        self.model = model
        self.temperature = temperature
    
    async def execute_task(
        self, task: EvaluationTask
    ) -> Tuple[List[StepResult], Any]:
        steps = []
        
        # プロンプトを構築
        prompt = self._build_prompt(task)
        
        # API呼び出し
        response = await self.client.chat.completions.create(
            model=self.model,
            messages=[{"role": "user", "content": prompt}],
            temperature=self.temperature,
        )
        
        content = response.choices[0].message.content
        tokens = response.usage.total_tokens
        
        # ステップを記録
        step = StepResult(
            step_number=1,
            action="gpt_completion",
            input_data={"prompt": prompt},
            output=content,
            success=True,
            tokens_used=tokens,
        )
        steps.append(step)
        
        return steps, content
    
    def _build_prompt(self, task: EvaluationTask) -> str:
        prompt = f"{task.description}\n\n"
        for key, value in task.input_data.items():
            prompt += f"{key}: {value}\n"
        return prompt
```

### Anthropic Claudeを使用したエージェント

```python
import os
from anthropic import AsyncAnthropic
from src.models import EvaluationTask, StepResult

class ClaudeAgent:
    def __init__(self, model: str = "claude-3-5-sonnet-20241022"):
        self.client = AsyncAnthropic(
            api_key=os.getenv("ANTHROPIC_API_KEY")
        )
        self.model = model
    
    async def execute_task(
        self, task: EvaluationTask
    ) -> Tuple[List[StepResult], Any]:
        steps = []
        
        prompt = self._build_prompt(task)
        
        message = await self.client.messages.create(
            model=self.model,
            max_tokens=1024,
            messages=[{"role": "user", "content": prompt}]
        )
        
        content = message.content[0].text
        tokens = message.usage.input_tokens + message.usage.output_tokens
        
        step = StepResult(
            step_number=1,
            action="claude_completion",
            input_data={"prompt": prompt},
            output=content,
            success=True,
            tokens_used=tokens,
        )
        steps.append(step)
        
        return steps, content
```

## 高度な実装

### マルチステップエージェント

```python
class MultiStepAgent:
    def __init__(self, client):
        self.client = client
    
    async def execute_task(
        self, task: EvaluationTask
    ) -> Tuple[List[StepResult], Any]:
        steps = []
        conversation = []
        
        # 初期プロンプト
        conversation.append({
            "role": "user",
            "content": self._build_initial_prompt(task)
        })
        
        # マルチターン対話
        for step_num in range(1, task.max_steps + 1):
            response = await self.client.chat.completions.create(
                model="gpt-4",
                messages=conversation,
            )
            
            content = response.choices[0].message.content
            
            step = StepResult(
                step_number=step_num,
                action="reasoning_step",
                input_data={"conversation": conversation[-1]},
                output=content,
                success=True,
                tokens_used=response.usage.total_tokens,
            )
            steps.append(step)
            
            conversation.append({
                "role": "assistant",
                "content": content
            })
            
            # 完了チェック
            if self._is_complete(content):
                break
            
            # 継続プロンプト
            continuation = self._get_continuation(task, content)
            if continuation:
                conversation.append({
                    "role": "user",
                    "content": continuation
                })
        
        final_output = steps[-1].output if steps else None
        return steps, final_output
    
    def _is_complete(self, response: str) -> bool:
        # 完了を示すキーワードをチェック
        return any(
            keyword in response.lower()
            for keyword in ["final answer", "conclusion", "completed"]
        )
```

### ツール使用エージェント

```python
import json

class ToolUsingAgent:
    def __init__(self, client):
        self.client = client
        self.tools = self._define_tools()
    
    def _define_tools(self):
        return [
            {
                "type": "function",
                "function": {
                    "name": "calculator",
                    "description": "Perform calculations",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "expression": {
                                "type": "string",
                                "description": "Math expression"
                            }
                        },
                        "required": ["expression"]
                    }
                }
            }
        ]
    
    async def execute_task(
        self, task: EvaluationTask
    ) -> Tuple[List[StepResult], Any]:
        steps = []
        messages = [{"role": "user", "content": task.description}]
        
        step_num = 1
        while step_num <= task.max_steps:
            response = await self.client.chat.completions.create(
                model="gpt-4",
                messages=messages,
                tools=self.tools,
            )
            
            message = response.choices[0].message
            
            # ツール呼び出しがある場合
            if message.tool_calls:
                for tool_call in message.tool_calls:
                    # ツール実行
                    result = await self._execute_tool(
                        tool_call.function.name,
                        json.loads(tool_call.function.arguments)
                    )
                    
                    step = StepResult(
                        step_number=step_num,
                        action=f"tool_call_{tool_call.function.name}",
                        input_data=json.loads(tool_call.function.arguments),
                        output=result,
                        success=True,
                    )
                    steps.append(step)
                    step_num += 1
                    
                    # ツール結果を会話に追加
                    messages.append({
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": str(result)
                    })
            else:
                # 最終回答
                step = StepResult(
                    step_number=step_num,
                    action="final_response",
                    input_data={},
                    output=message.content,
                    success=True,
                )
                steps.append(step)
                break
            
            step_num += 1
        
        final_output = steps[-1].output if steps else None
        return steps, final_output
    
    async def _execute_tool(self, name: str, args: dict) -> str:
        if name == "calculator":
            try:
                result = eval(args["expression"])
                return str(result)
            except Exception as e:
                return f"Error: {str(e)}"
        return "Unknown tool"
```

## エージェントの評価

### 基本的な評価

```python
from src.evaluator import AgentEvaluator
from src.models import AgentConfig, AgentCapability
from src.benchmarks import PlanningBenchmark

# エージェントの設定
agent_config = AgentConfig(
    name="My Custom Agent",
    version="1.0",
    model="gpt-4",
    provider="openai",
    capabilities=[AgentCapability.PLANNING, AgentCapability.REASONING]
)

# エージェントのインスタンス化
my_agent = MyCustomAgent()

# 評価器の作成
evaluator = AgentEvaluator(agent_config=agent_config, verbose=True)

# 評価の実行
result = await evaluator.evaluate_benchmark(
    benchmark_name="Planning Benchmark",
    tasks=PlanningBenchmark.get_tasks(),
    agent_executor=my_agent.execute_task,
)
```

### 複数エージェントの比較

```python
agents = [
    ("GPT-4", GPTAgent(model="gpt-4")),
    ("GPT-3.5", GPTAgent(model="gpt-3.5-turbo")),
    ("Claude", ClaudeAgent()),
]

results = []

for name, agent in agents:
    config = AgentConfig(
        name=name,
        version="1.0",
        model=name.lower(),
        provider="openai" if "GPT" in name else "anthropic",
        capabilities=[AgentCapability.PLANNING]
    )
    
    evaluator = AgentEvaluator(agent_config=config)
    
    result = await evaluator.evaluate_benchmark(
        benchmark_name="Planning",
        tasks=PlanningBenchmark.get_tasks(),
        agent_executor=agent.execute_task,
    )
    results.append(result)

# 比較レポート生成
from src.reporter import EvaluationReporter
reporter = EvaluationReporter()
reporter.compare_results(results)
```

## ベストプラクティス

### 1. エラーハンドリング

```python
async def execute_task(self, task):
    steps = []
    try:
        # タスク実行
        result = await self._do_work(task)
        step = StepResult(
            step_number=1,
            action="work",
            input_data=task.input_data,
            output=result,
            success=True,
        )
    except Exception as e:
        step = StepResult(
            step_number=1,
            action="work",
            input_data=task.input_data,
            output=None,
            success=False,
            error=str(e),
        )
    steps.append(step)
    return steps, step.output
```

### 2. トークン数の追跡

```python
# OpenAIの場合
tokens = response.usage.total_tokens

step = StepResult(
    ...,
    tokens_used=tokens,
)
```

### 3. レイテンシの測定

```python
import time

start = time.time()
response = await self.client.chat.completions.create(...)
latency = (time.time() - start) * 1000  # ミリ秒

step = StepResult(
    ...,
    latency_ms=latency,
)
```

### 4. 段階的なデバッグ

```python
class DebuggableAgent:
    def __init__(self, debug=False):
        self.debug = debug
    
    async def execute_task(self, task):
        if self.debug:
            print(f"Executing task: {task.name}")
            print(f"Input: {task.input_data}")
        
        # 実装...
        
        if self.debug:
            print(f"Output: {final_output}")
```

## 次のステップ

- [ベンチマーク詳細](./BENCHMARKS.md) - カスタムベンチマークの作成
- [評価方法論](./METHODOLOGY.md) - スコアリングの仕組み
- [サンプルコード](../examples/) - 実装例

## トラブルシューティング

### Q: タイムアウトエラーが発生する

A: `task.timeout_seconds`を増やすか、エージェントの処理を最適化してください。

### Q: スコアが低い

A: 
- ステップ数を確認（max_stepsを超えていないか）
- 出力が評価基準を満たしているか確認
- デバッグモードで詳細を確認
