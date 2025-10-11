# クイックスタートガイド

このガイドでは、AI Agent Evaluatorを最速で使い始める方法を説明します。

## 5分でスタート

### ステップ1: リポジトリのクローン

```bash
cd /path/to/your/workspace
git clone <repository-url>
cd ai-agent-evaluator
```

### ステップ2: 環境変数の設定

```bash
# .envファイルを作成
cp .env.example .env

# エディタで.envを開き、APIキーを設定
# OPENAI_API_KEY=your_api_key_here
```

### ステップ3: インストール

#### オプションA: uvを使用（推奨）

```bash
# uvがない場合はインストール
curl -LsSf https://astral.sh/uv/install.sh | sh

# 依存関係のインストール
uv pip install -e .
```

#### オプションB: Dockerを使用

```bash
# Dockerイメージをビルド
docker-compose build

# すぐに実行
docker-compose up evaluator
```

### ステップ4: 実行

```bash
# ローカルで実行
python examples/run_evaluation.py

# またはDockerで実行
docker-compose up evaluator
```

## 初回実行時の動作

初回実行時、以下のベンチマークが自動実行されます：

1. **Planning Benchmark** (5タスク)
   - プランニング能力の評価
   - 所要時間: 約2-3分

2. **Tool Use Benchmark** (6タスク)
   - ツール使用能力の評価
   - 所要時間: 約2-3分

3. **Reflection Benchmark** (6タスク)
   - リフレクション能力の評価
   - 所要時間: 約2-3分

**合計所要時間**: 約5-10分
**予想コスト**: $0.50-1.00（GPT-4使用時）

## 結果の確認

評価完了後、`evaluation_results/`ディレクトリに以下のレポートが生成されます：

```
evaluation_results/
├── Planning_Benchmark_GPT-4_Sample_Agent_20251002_065900.json
├── Planning_Benchmark_GPT-4_Sample_Agent_20251002_065900.csv
├── Planning_Benchmark_GPT-4_Sample_Agent_20251002_065900.md
├── Planning_Benchmark_GPT-4_Sample_Agent_20251002_065900.html
└── comparison.html
```

### HTML レポートの表示

```bash
# macOSの場合
open evaluation_results/*.html

# Linuxの場合
xdg-open evaluation_results/*.html
```

## 基本的なカスタマイズ

### 特定のベンチマークのみ実行

`examples/run_evaluation.py`を編集：

```python
# すべてのベンチマークではなく、プランニングのみ
benchmarks = [
    ("Planning Benchmark", PlanningBenchmark.get_tasks()),
]
```

### モデルの変更

```python
# GPT-4の代わりにGPT-3.5を使用
agent = SampleAgent(model="gpt-3.5-turbo", temperature=0.7)

agent_config = AgentConfig(
    name="GPT-3.5 Sample Agent",
    version="1.0",
    model="gpt-3.5-turbo",
    provider="openai",
    temperature=0.7,
    capabilities=[AgentCapability.PLANNING, AgentCapability.REASONING],
)
```

### 温度パラメータの調整

```python
# より決定論的な出力（temperature=0）
agent = SampleAgent(model="gpt-4", temperature=0.0)

# より創造的な出力（temperature=1.0）
agent = SampleAgent(model="gpt-4", temperature=1.0)
```

## 次のステップ

✅ 基本的な評価を実行できるようになりました

次は以下を試してください：

1. **カスタムエージェントの作成**
   - `examples/sample_agent.py`を参考に独自のエージェントを実装
   - [詳細ガイド](./CUSTOM_AGENT.md)

2. **カスタムベンチマークの作成**
   - 独自の評価タスクを定義
   - [ベンチマーク詳細](./BENCHMARKS.md)

3. **評価方法論の理解**
   - スコアリングの仕組みを学ぶ
   - [方法論ドキュメント](./METHODOLOGY.md)

4. **複数モデルの比較**
   - GPT-4、GPT-3.5、Claudeなどを比較
   - 比較レポートの生成

## トラブルシューティング

### エラー: "OPENAI_API_KEY environment variable is required"

**解決方法**: `.env`ファイルにAPIキーを設定してください

```bash
# .envファイルを編集
OPENAI_API_KEY=sk-...your-key-here...
```

### エラー: "ModuleNotFoundError"

**解決方法**: 依存関係を再インストール

```bash
uv pip install -e .
```

### Docker実行時のエラー

**解決方法**: Dockerイメージを再ビルド

```bash
docker-compose down
docker-compose build --no-cache
docker-compose up evaluator
```

### 評価が遅い

**解決方法**: 
- より高速なモデル（gpt-3.5-turbo）を使用
- タスク数を減らす
- max_stepsを調整

## よくある質問

### Q: コストはどのくらいかかりますか？

A: GPT-4使用時、全ベンチマーク実行で約$0.50-1.00です。GPT-3.5-turboなら約$0.05-0.10です。

### Q: オフラインで実行できますか？

A: 現在はOpenAI APIが必要ですが、ローカルLLMに対応予定です。

### Q: 結果は再現可能ですか？

A: `temperature=0`に設定することで、ある程度の再現性が得られます。ただしLLMの確率的性質により完全な再現は保証されません。

### Q: カスタムベンチマークを追加できますか？

A: はい！`src/benchmarks/`に新しいベンチマークファイルを追加できます。詳細は[ベンチマークガイド](./BENCHMARKS.md)を参照してください。

## ヘルプの入手

- **ドキュメント**: `docs/`ディレクトリ
- **サンプルコード**: `examples/`ディレクトリ
- **Issue報告**: GitHubのIssues

次のページ: [カスタムエージェント作成ガイド](./CUSTOM_AGENT.md)
