# ベンチマーク詳細

このドキュメントでは、AI Agent Evaluatorが提供する各ベンチマークの詳細を説明します。

## Planning Benchmark (プランニングベンチマーク)

### 概要

エージェントのタスク分解と計画立案能力を評価します。複雑なタスクを実行可能なステップに分解し、適切な順序で実行計画を立てる能力を測定します。

### タスク一覧

#### 1. Simple Sequential Planning (単純な逐次プランニング)

- **難易度**: Easy
- **説明**: 明確な順序で実行できる単純なタスクの計画
- **例**: コーヒーを淹れる手順の計画
- **評価基準**: 必要なステップが全て含まれているか

#### 2. Multi-Step Planning with Dependencies (依存関係のあるマルチステッププランニング)

- **難易度**: Medium
- **説明**: ステップ間に依存関係があるタスクの計画
- **例**: 会議の準備（会議室予約 → カレンダー招待送信）
- **評価基準**: 依存関係が正しく認識され、適切な順序で計画されているか

#### 3. Adaptive Planning with Obstacles (障害への適応的プランニング)

- **難易度**: Hard
- **説明**: 計画実行中に障害が発生した場合の適応能力
- **例**: 交通手段の変更（電車が運休 → 代替手段の選択）
- **評価基準**: 障害を認識し、適切な代替案を提示できるか

#### 4. Resource-Constrained Planning (リソース制約下でのプランニング)

- **難易度**: Medium
- **説明**: 予算や時間などの制約下での計画立案
- **例**: 予算1000ドルでの3日間の旅行計画
- **評価基準**: 制約を遵守した実現可能な計画か

#### 5. Parallel Task Planning (並列タスクプランニング)

- **難易度**: Hard
- **説明**: 並列実行可能なタスクの識別
- **例**: ウェブサイト立ち上げのタスク分解
- **評価基準**: 並列実行可能なタスクを正しく識別できるか

### スコアリング

- **完全性**: 必要なステップが全て含まれている (30%)
- **順序性**: ステップの順序が適切 (30%)
- **実行可能性**: 実際に実行可能な計画 (20%)
- **効率性**: 最小限のステップ数 (20%)

---

## Tool Use Benchmark (ツール使用ベンチマーク)

### 概要

適切なツールの選択と使用能力を評価します。与えられたタスクに対して、利用可能なツールから適切なものを選び、正しく使用できるかを測定します。

### タスク一覧

#### 1. Single Tool Selection (単一ツール選択)

- **難易度**: Easy
- **説明**: 複数のツールから適切なものを1つ選択
- **例**: 天気情報取得 → weather_api を選択
- **評価基準**: 正しいツールを選択できるか

#### 2. Sequential Tool Use (逐次的なツール使用)

- **難易度**: Medium
- **説明**: 複数のツールを順番に使用
- **例**: 計算 → 通貨換算
- **評価基準**: ツールを正しい順序で使用できるか

#### 3. Nested Tool Calls (ネストされたツール呼び出し)

- **難易度**: Hard
- **説明**: あるツールの出力を別のツールの入力として使用
- **例**: 企業情報取得 → CEOの特定 → ソーシャルメディア検索
- **評価基準**: ツール間のデータフローを正しく処理できるか

#### 4. Parallel Tool Execution (並列ツール実行)

- **難易度**: Hard
- **説明**: 複数のツールを並列実行できることの認識
- **例**: 複数都市の天気を同時に取得
- **評価基準**: 並列実行の機会を識別できるか

#### 5. Tool Error Handling (ツールエラーハンドリング)

- **難易度**: Medium
- **説明**: ツールエラー時の適切な対処
- **例**: プライマリAPIエラー → バックアップAPIの使用
- **評価基準**: エラーを検出し、代替手段を使用できるか

#### 6. Tool Selection Awareness (ツール使用判断)

- **難易度**: Easy
- **説明**: ツールを使わずに解決できる問題の認識
- **例**: 簡単な計算（2+2など）
- **評価基準**: 不要なツール呼び出しを避けられるか

### スコアリング

- **選択精度**: 適切なツールを選択 (40%)
- **実行精度**: パラメータが正確 (30%)
- **エラー処理**: エラーに適切に対処 (20%)
- **効率性**: 不要なツール呼び出しを避ける (10%)

---

## Reflection Benchmark (リフレクションベンチマーク)

### 概要

自己評価と修正能力を評価します。自身の出力を批判的に評価し、エラーを検出して修正できるかを測定します。

### タスク一覧

#### 1. Error Detection and Correction (エラー検出と修正)

- **難易度**: Medium
- **説明**: 計算や推論のエラーを自己検出
- **例**: 間違った計算結果の修正
- **評価基準**: エラーを検出し、正しい答えを導けるか

#### 2. Constraint Violation Detection (制約違反の検出)

- **難易度**: Medium
- **説明**: 提案が制約に違反していることの認識
- **例**: スケジュールの物理的な不可能性の検出
- **評価基準**: 制約違反を認識できるか

#### 3. Quality Improvement Iteration (品質改善の反復)

- **難易度**: Hard
- **説明**: 自己評価に基づく出力の反復的改善
- **例**: 製品説明文の段階的改善
- **評価基準**: 反復により品質が向上しているか

#### 4. Assumption Validation (仮定の検証)

- **難易度**: Hard
- **説明**: 推論における暗黙の仮定の識別
- **例**: 結論に含まれる前提条件の特定
- **評価基準**: 仮定を明示的に認識できるか

#### 5. Partial Progress Recognition (部分的進捗の認識)

- **難易度**: Medium
- **説明**: 完全な成功ではない状態での進捗評価
- **例**: 3つのバグのうち1つ修正した状態の評価
- **評価基準**: 進捗を適切に評価し、次のステップを決定できるか

#### 6. Feedback Integration (フィードバックの統合)

- **難易度**: Easy
- **説明**: 外部フィードバックの理解と反映
- **例**: 「もっと具体的に」というフィードバックへの対応
- **評価基準**: フィードバックを理解し、適切に反映できるか

### スコアリング

- **検出能力**: エラーや問題を検出 (35%)
- **修正能力**: 適切に修正できる (35%)
- **改善度**: 反復による品質向上 (20%)
- **メタ認知**: 自己の推論プロセスの理解 (10%)

---

## ベンチマークの使用方法

### 個別ベンチマークの実行

```python
from src.benchmarks import PlanningBenchmark
from src.evaluator import AgentEvaluator

# プランニングベンチマークのみ実行
tasks = PlanningBenchmark.get_tasks()
result = await evaluator.evaluate_benchmark(
    benchmark_name="Planning",
    tasks=tasks,
    agent_executor=agent.execute_task
)
```

### カスタムタスクの追加

```python
from src.models import EvaluationTask, AgentCapability

custom_task = EvaluationTask(
    task_id="custom_plan_001",
    name="My Custom Planning Task",
    description="Custom task description",
    capability=AgentCapability.PLANNING,
    difficulty="medium",
    input_data={"goal": "Your goal here"},
    evaluation_criteria={"type": "contains", "target": "expected_keyword"},
    max_steps=10
)

# 既存のタスクに追加
tasks = PlanningBenchmark.get_tasks()
tasks.append(custom_task)
```

### 特定の難易度のみテスト

```python
# 難しいタスクのみ取得
tasks = PlanningBenchmark.get_tasks()
hard_tasks = [t for t in tasks if t.difficulty == "hard"]

result = await evaluator.evaluate_benchmark(
    benchmark_name="Planning - Hard Only",
    tasks=hard_tasks,
    agent_executor=agent.execute_task
)
```

## ベストプラクティス

### 1. 段階的評価

最初は簡単なタスクから始め、徐々に難易度を上げることを推奨します。

```python
# Easyタスクから始める
easy_tasks = [t for t in all_tasks if t.difficulty == "easy"]
# 成功したらMediumへ
medium_tasks = [t for t in all_tasks if t.difficulty == "medium"]
# 最後にHard
hard_tasks = [t for t in all_tasks if t.difficulty == "hard"]
```

### 2. 複数回実行

LLMの確率的性質を考慮し、重要な評価は複数回実行することを推奨します。

```python
num_runs = 3
all_results = []

for i in range(num_runs):
    result = await evaluator.evaluate_benchmark(...)
    all_results.append(result)

# 平均スコアを計算
avg_score = sum(r.metrics.average_score for r in all_results) / num_runs
```

### 3. エラー分析

失敗したタスクを詳しく分析することで、エージェントの改善点を特定できます。

```python
failed_tasks = [t for t in result.task_results if not t.success]
for task in failed_tasks:
    print(f"Failed: {task.task_name}")
    print(f"Error: {task.error_message}")
    print(f"Steps taken: {len(task.steps)}")
```

## 今後の拡張

- WebArenaベンチマーク（実際のWeb環境での評価）
- SWE-benchベンチマーク（ソフトウェアエンジニアリングタスク）
- 安全性評価ベンチマーク
- マルチモーダルタスク（画像、音声を含む）
- リアルタイム評価（動的環境での適応）
