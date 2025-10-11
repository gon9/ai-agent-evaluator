# AI Agent Evaluator

最新の研究に基づいたAIエージェント評価フレームワークです。エージェントの能力を多角的に評価し、詳細なレポートを生成します。

## 概要

このフレームワークは、2024-2025年の最新研究（IBM Research、AgentBench、GAIA、WebArenaなど）に基づき、AIエージェントを包括的に評価します。

### 主要機能

- 📊 **多次元評価**: プランニング、ツール使用、リフレクション、推論能力を評価
- 📈 **詳細なメトリクス**: 成功率、コスト効率、レイテンシ、能力別スコア
- 🎯 **Langfuse統合**: 自動トレーシング、リアルタイムダッシュボード、LLM-as-a-Judge（デフォルト）
- 📝 **豊富なレポート**: JSON、CSV、Markdown、HTML形式のレポート生成
- 🐳 **Docker対応**: ローカル環境を汚さないコンテナ実行
- 🔄 **拡張可能**: カスタムベンチマークやエージェントの追加が容易

### 評価する能力

1. **プランニング (Planning)**: タスクを段階的に分解し、実行計画を立てる能力
2. **ツール使用 (Tool Use)**: 適切なツールを選択・実行する能力
3. **リフレクション (Reflection)**: 自己評価とエラー修正能力
4. **推論 (Reasoning)**: 論理的思考と問題解決能力
5. **メモリ (Memory)**: コンテキストの保持と参照能力
6. **マルチターン対話 (Multi-turn)**: 複数ステップの対話処理能力

## クイックスタート

### 前提条件

- Python 3.11以上
- Docker & Docker Compose（Dockerで実行する場合）
- uv（Pythonパッケージマネージャ）
- OpenAI API Key（またはその他のLLM APIキー）
- Langfuse（デフォルトバックエンド - セルフホストまたはクラウド）

### インストール

#### uvを使用した場合（推奨）

```bash
# uvのインストール（未インストールの場合）
curl -LsSf https://astral.sh/uv/install.sh | sh

# 依存関係のインストール
uv pip install -e .

# 環境変数の設定
cp .env.example .env
# .envファイルを編集してAPIキーを設定
```

#### Dockerを使用する場合（推奨）

```bash
# 環境変数の設定
cp .env.example .env
# .envファイルを編集してAPIキーを設定

# Langfuseのセットアップ（初回のみ）
./scripts/setup_langfuse.sh

# すべてのサービスを起動（Langfuse + Evaluator）
docker-compose up

# Langfuseダッシュボードにアクセス
# http://localhost:3000
```

**シンプル版（Langfuse無し）**:
```bash
docker-compose -f docker-compose.simple.yml up evaluator
```

### 基本的な使い方

```bash
# サンプル評価の実行（Langfuse有効）
python examples/run_evaluation.py

# Langfuse Dashboardで結果を確認
# http://localhost:3000
```

または

```bash
# Dockerで実行（Langfuseサーバー込み）
docker-compose up evaluator

# Dashboardにアクセス: http://localhost:3000
```

## アーキテクチャ

```
ai-agent-evaluator/
├── src/
│   ├── models.py          # データモデル定義
│   ├── evaluator.py       # 評価エンジン
│   ├── reporter.py        # レポート生成
│   └── benchmarks/        # ベンチマークタスク
│       ├── planning.py    # プランニング評価
│       ├── tool_use.py    # ツール使用評価
│       └── reflection.py  # リフレクション評価
├── examples/
│   ├── sample_agent.py    # サンプルエージェント実装
│   └── run_evaluation.py  # 評価実行スクリプト
├── evaluation_results/    # 評価結果の保存先
├── Dockerfile
├── docker-compose.yml
└── pyproject.toml
```

## 詳細な使い方

### カスタムエージェントの評価

```python
import asyncio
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

# エージェント実行関数の定義
async def my_agent_executor(task):
    # タスクを実行し、ステップと最終出力を返す
    steps = []
    final_output = "結果"
    return steps, final_output

# 評価の実行
evaluator = AgentEvaluator(agent_config)
result = await evaluator.evaluate_benchmark(
    benchmark_name="Planning",
    tasks=PlanningBenchmark.get_tasks(),
    agent_executor=my_agent_executor
)
```

### カスタムベンチマークの作成

```python
from src.models import AgentCapability, EvaluationTask

# カスタムタスクの定義
custom_tasks = [
    EvaluationTask(
        task_id="custom_001",
        name="カスタムタスク",
        description="タスクの説明",
        capability=AgentCapability.REASONING,
        difficulty="medium",
        input_data={"query": "質問内容"},
        evaluation_criteria={"type": "contains", "target": "期待される答え"},
        max_steps=5
    )
]

# 評価の実行
result = await evaluator.evaluate_benchmark(
    benchmark_name="Custom Benchmark",
    tasks=custom_tasks,
    agent_executor=my_agent_executor
)
```

### レポートの生成

```python
from src.reporter import EvaluationReporter

reporter = EvaluationReporter(output_dir="./results")

# 各種レポートの生成
json_path = reporter.save_json(result)
csv_path = reporter.save_csv(result)
md_path = reporter.generate_markdown_report(result)
html_path = reporter.generate_html_report(result)

# 複数結果の比較
comparison_path = reporter.compare_results([result1, result2, result3])
```

## 評価メトリクス

フレームワークは以下のメトリクスを計測します：

- **成功率 (Success Rate)**: タスク完了の割合
- **平均スコア (Average Score)**: 0.0〜1.0のスコア
- **トークン使用量**: 総トークン数とタスクあたりの平均
- **コスト**: APIコストの計算（タスクあたり・総計）
- **レイテンシ**: 平均応答時間（ミリ秒）
- **能力別スコア**: 各能力（プランニング、ツール使用など）のスコア

## ベンチマーク

### Planning Benchmark

エージェントのプランニング能力を評価：

- 単純な逐次プランニング
- 依存関係のあるマルチステッププランニング
- 障害への適応的プランニング
- リソース制約下でのプランニング
- 並列タスクの識別

### Tool Use Benchmark

ツール使用能力を評価：

- 単一ツールの選択
- 逐次的なツール使用
- ネストされたツール呼び出し
- 並列ツール実行
- ツールエラーのハンドリング
- ツール使用の適切性判断

### Reflection Benchmark

リフレクション能力を評価：

- エラー検出と修正
- 制約違反の認識
- 品質改善の反復
- 仮定の検証
- 進捗の認識
- フィードバックの統合

## 研究基盤

このフレームワークは以下の最新研究に基づいています：

1. **AgentBench** (THUDM, 2023): マルチ環境でのLLMエージェント評価
2. **GAIA** (Meta, 2023): 汎用AIアシスタントベンチマーク
3. **WebArena** (CMU, 2023): リアルなWeb環境でのエージェント評価
4. **IBM Research Survey** (2025): 120のエージェント評価フレームワークのサーベイ
5. **Berkeley Function-Calling Leaderboard**: ツール使用能力の評価
6. **MINT**: マルチターン対話とツール使用の評価

## 開発

### テストの実行

```bash
pytest tests/
```

### コードフォーマット

```bash
black src/ examples/
ruff check src/ examples/
```

### 型チェック

```bash
mypy src/
```

## ライセンス

MIT License

## 貢献

Issue、Pull Requestを歓迎します。大きな変更の場合は、まずIssueで議論してください。

## 今後の拡張予定

- [ ] より多くのベンチマーク（WebArena、SWE-benchなど）
- [ ] Anthropic Claude、Google Geminiなど他のLLMサポート
- [ ] 安全性評価の強化
- [ ] 継続的ベンチマークの更新
- [ ] マルチエージェント評価
- [ ] グラフィカルなダッシュボード

## サポート

質問や問題がある場合は、GitHubのIssueを作成してください。
