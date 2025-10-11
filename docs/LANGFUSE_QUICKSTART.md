# Langfuse クイックスタートガイド

このガイドでは、Langfuseバックエンドを使用してAIエージェント評価を始める方法を説明します。

## 🚀 5分でスタート

### オプション1: Docker Compose（推奨）

```bash
# 1. セットアップスクリプトを実行
./scripts/setup_langfuse.sh

# 2. Langfuseダッシュボードにアクセス
open http://localhost:3000

# 3. アカウント作成とプロジェクト作成

# 4. 評価を実行
docker-compose -f docker-compose.langfuse.yml up evaluator
```

### オプション2: Langfuse Cloud

```bash
# 1. Langfuse Cloudに登録
# https://cloud.langfuse.com または https://us.cloud.langfuse.com

# 2. プロジェクトを作成してAPIキーを取得

# 3. .envファイルを設定
cat >> .env << EOF
LANGFUSE_PUBLIC_KEY=pk-lf-your-key-here
LANGFUSE_SECRET_KEY=sk-lf-your-key-here
LANGFUSE_HOST=https://cloud.langfuse.com
EOF

# 4. 評価を実行
python examples/run_evaluation.py
```

## 📊 最初の評価を実行

### 基本的な使い方

```python
import asyncio
from src.evaluator import AgentEvaluator
from src.models import AgentConfig, AgentCapability
from src.benchmarks import PlanningBenchmark
from examples.sample_agent import SampleAgent

# エージェント設定
agent_config = AgentConfig(
    name="GPT-4 Agent",
    version="1.0",
    model="gpt-4",
    provider="openai",
    capabilities=[AgentCapability.PLANNING]
)

# エージェント作成
agent = SampleAgent(model="gpt-4")

# 評価器作成（Langfuseは自動的に有効）
evaluator = AgentEvaluator(
    agent_config=agent_config,
    use_langfuse=True  # デフォルトでTrue
)

# 評価実行
async def main():
    result = await evaluator.evaluate_benchmark(
        benchmark_name="Planning Benchmark",
        tasks=PlanningBenchmark.get_tasks(),
        agent_executor=agent.execute_task
    )
    
    # ダッシュボードURLを表示
    print(f"View results: {result.environment['langfuse_dashboard']}")

asyncio.run(main())
```

### Langfuse無効化（従来の動作）

```python
# Langfuseを使わない場合
evaluator = AgentEvaluator(
    agent_config=agent_config,
    use_langfuse=False
)
```

## 🎯 Langfuseダッシュボードの使い方

### 1. トレースの表示

評価実行後、以下のURLでトレースを確認できます：

```
http://localhost:3000/traces
```

各トレースには以下が含まれます：
- タスク名と説明
- 実行時間
- コスト
- 各ステップの詳細

### 2. 個別トレースの確認

```python
# 評価結果から直接アクセス
for task_result in result.task_results:
    trace_id = task_result.metadata.get("langfuse_trace_id")
    dashboard_url = task_result.metadata.get("langfuse_dashboard_url")
    print(f"{task_result.task_name}: {dashboard_url}")
```

### 3. スコアの確認

Langfuseは自動的に以下のスコアを記録します：
- `task_success`: タスクの成功/失敗
- `task_score`: 0.0-1.0のスコア
- `cost_usd`: APIコスト

## 📈 高度な使い方

### カスタムトレーシング

```python
from langfuse.decorators import observe

class CustomAgent:
    def __init__(self):
        self.langfuse = evaluator.langfuse_backend
    
    @observe(name="custom_step")
    async def custom_operation(self, data):
        # 自動的にトレース
        result = await self.process(data)
        return result
```

### カスタムスコアの追加

```python
# 評価後にカスタムスコアを追加
langfuse = evaluator.langfuse_backend

for task_result in result.task_results:
    trace_id = task_result.metadata["langfuse_trace_id"]
    
    # カスタム評価
    langfuse.score_trace(
        trace_id=trace_id,
        name="custom_quality",
        value=0.85,
        comment="High quality response"
    )
```

### セッションとユーザーのトラッキング

```python
# トレース作成時にセッション・ユーザー情報を追加
trace_id = langfuse.create_trace(
    name="User Evaluation",
    user_id="user-123",
    session_id="session-456",
    tags=["production", "important"]
)
```

## トラブルシューティング

### Langfuseに接続できない

```bash
# サーバーの状態を確認
docker-compose ps

# ログを確認
docker-compose logs langfuse-server

# 再起動
docker-compose restart langfuse-server
```

### トレースが表示されない

```python
# フラッシュを明示的に実行
evaluator.langfuse_backend.flush()

# または数秒待つ（自動的にバッチ送信）
import time
time.sleep(5)
```

### APIキーが無効

```bash
# .envファイルを確認
cat .env | grep LANGFUSE

# Langfuseダッシュボードで新しいキーを生成
# Settings → API Keys → Create new key
```

## 📊 ダッシュボードの機能

### Traces（トレース）

すべての評価実行の履歴：
- フィルタリング（タグ、ユーザー、日付）
- 検索
- ソート

### Sessions（セッション）

関連するトレースのグループ：
- 評価バッチごとの分析
- ユーザーごとの集計

### Users（ユーザー）

ユーザー別の統計：
- トークン使用量
- コスト
- 成功率

### Scores（スコア）

評価メトリクスの分析：
- 時系列グラフ
- 分布図
- 比較

### Datasets（データセット）

ベンチマークの管理：
- タスクの追加・編集
- バージョン管理
- インポート・エクスポート

## 🎓 次のステップ

### 1. カスタム評価関数を作成

```python
# LLM-as-a-Judgeを使った自動評価
from langfuse import Langfuse

langfuse = Langfuse()

def evaluate_quality(trace_id, output):
    # GPT-4で品質を評価
    score = evaluate_with_llm(output)
    
    langfuse.score(
        trace_id=trace_id,
        name="llm_judge_quality",
        value=score,
        comment=f"Evaluated by GPT-4"
    )
```

### 2. データセットを作成

```python
# ベンチマークタスクをLangfuseに登録
dataset = langfuse.create_dataset(
    name="Custom Benchmark v1.0",
    description="My custom evaluation tasks"
)

for task in my_tasks:
    dataset.create_item(
        input=task.input_data,
        expected_output=task.expected_output
    )
```

### 3. A/Bテストを実行

```python
# 複数モデルを比較
models = ["gpt-4", "gpt-3.5-turbo", "claude-3-opus"]

for model in models:
    agent = SampleAgent(model=model)
    result = await evaluator.evaluate_benchmark(
        benchmark_name=f"Comparison - {model}",
        tasks=tasks,
        agent_executor=agent.execute_task
    )
```

## 📚 参考資料

- [Langfuse公式ドキュメント](https://langfuse.com/docs)
- [移行ガイド](./MIGRATION_TO_LANGFUSE.md)
- [統合の詳細](./LANGFUSE_INTEGRATION.md)
- [高度な使い方](./LANGFUSE_ADVANCED.md)（今後追加）

## 💡 ヒント

### パフォーマンス最適化

```python
# バッチ処理で効率化
evaluator.langfuse_backend.client.batch_size = 100

# フラッシュ間隔の調整
evaluator.langfuse_backend.client.flush_interval = 1.0  # 秒
```

### コスト削減

```python
# サンプリングレート設定（10%のトレースのみ送信）
evaluator = AgentEvaluator(
    agent_config=agent_config,
    langfuse_config={
        "sample_rate": 0.1
    }
)
```

### セキュリティ

```bash
# 本番環境では環境変数から読み込む
export LANGFUSE_PUBLIC_KEY="pk-lf-..."
export LANGFUSE_SECRET_KEY="sk-lf-..."

# .envファイルは.gitignoreに含める
echo ".env" >> .gitignore
```

---

質問や問題がある場合は、GitHubのIssuesで報告してください！
