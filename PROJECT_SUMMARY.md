# AI Agent Evaluator - プロジェクトサマリー

## 🎯 プロジェクト概要

最新の研究（2024-2025年）に基づいたAIエージェント評価フレームワーク。エージェントの能力を多角的に評価し、詳細なレポートを生成します。

**作成日**: 2025年10月2日  
**バージョン**: 0.2.0 (Langfuse v3統合版)  
**ライセンス**: MIT  
**最終更新**: 2025年10月4日

## 📚 研究基盤

このフレームワークは以下の最新研究に基づいています：

1. **IBM Research Survey (2025)**: 120のエージェント評価フレームワークのサーベイ
2. **AgentBench (THUDM, 2023)**: マルチ環境でのLLMエージェント評価
3. **GAIA (Meta, 2023)**: 汎用AIアシスタントベンチマーク
4. **WebArena (CMU, 2023)**: リアルなWeb環境でのエージェント評価
5. **Berkeley Function-Calling Leaderboard**: ツール使用能力の評価
6. **MINT**: マルチターン対話とツール使用の評価

## 🚀 主要機能

### 🎯 Langfuse統合（v0.2.0）
- ✅ **自動トレーシング**: 全てのLLM呼び出しを自動記録
- ✅ **リアルタイムダッシュボード**: http://localhost:3000
- ✅ **LLM-as-a-Judge**: GPT-4による自動評価
- ✅ **コスト追跡**: トークン使用量・API コストの可視化
- ✅ **パフォーマンス分析**: レイテンシ・スループット測定
- ✅ **セルフホスト対応**: Docker Composeで簡単デプロイ

### 評価能力
- ✅ **プランニング**: タスク分解と計画立案（5タスク）
- ✅ **ツール使用**: 適切なツール選択と実行（6タスク）
- ✅ **リフレクション**: 自己評価と修正（6タスク）
- 🔄 **推論**: 論理的思考（実装予定）
- 🔄 **メモリ**: コンテキスト保持（実装予定）

### メトリクス
- 成功率（Success Rate）
- 平均スコア（0.0-1.0）
- コスト効率（トークン使用量、API コスト）
- レイテンシ（平均応答時間）
- 能力別スコア

### レポート形式
- JSON（機械可読）
- CSV（データ分析用）
- Markdown（ドキュメント用）
- HTML（ビジュアルレポート）
- 比較レポート（複数結果の比較）

## 📁 プロジェクト構造

```
ai-agent-evaluator/
├── src/                      # コアフレームワーク
│   ├── models.py            # データモデル（Pydantic）
│   ├── evaluator.py         # 評価エンジン
│   ├── reporter.py          # レポート生成
│   └── benchmarks/          # ベンチマークタスク
│       ├── planning.py      # プランニング評価
│       ├── tool_use.py      # ツール使用評価
│       └── reflection.py    # リフレクション評価
│
├── examples/                 # サンプル実装
│   ├── sample_agent.py      # OpenAI GPTエージェント
│   └── run_evaluation.py    # 評価実行スクリプト
│
├── tests/                    # ユニットテスト
│   ├── test_models.py
│   ├── test_evaluator.py
│   └── test_benchmarks.py
│
├── docs/                     # ドキュメント
│   ├── QUICKSTART.md        # クイックスタートガイド
│   ├── CUSTOM_AGENT.md      # カスタムエージェント作成
│   ├── BENCHMARKS.md        # ベンチマーク詳細
│   └── METHODOLOGY.md       # 評価方法論
│
├── notebooks/                # Jupyter Notebook
│   └── example_evaluation.ipynb
│
├── Dockerfile               # Docker設定（Python 3.12）
├── Dockerfile.optimized     # 最適化版（マルチステージビルド）
├── Dockerfile.alpine        # 超軽量版（Alpine Linux）
├── docker-compose.yml       # Langfuse v3構成（デフォルト）
├── Makefile                 # 便利なコマンド
└── README.md                # メインドキュメント
```

## 🛠 技術スタック

### 言語・ランタイム
- Python 3.12+（2028年10月までサポート）
- uv（高速パッケージマネージャ）

### 主要ライブラリ
- **pydantic** (2.0+): データモデル・バリデーション
- **openai** (1.0+): OpenAI API
- **anthropic** (0.25+): Anthropic Claude API
- **langfuse** (2.50+): トレーシング・評価バックエンド
- **pandas** (2.0+): データ分析
- **rich** (13.0+): CLIユーザーインターフェース
- **jinja2** (3.1+): テンプレートエンジン
- **pytest** (7.0+): テストフレームワーク
- **opentelemetry**: 標準トレーシングプロトコル

### インフラ
- **Docker & Docker Compose**: マルチステージビルド対応
- **Langfuse v3**: PostgreSQL + ClickHouse + Redis + MinIO
- GitHub Actions（CI/CD予定）

## 📊 評価ベンチマーク詳細

### Planning Benchmark
| タスク | 難易度 | 説明 |
|--------|--------|------|
| Simple Sequential Planning | Easy | 単純な逐次プランニング |
| Multi-Step with Dependencies | Medium | 依存関係のあるプランニング |
| Adaptive Planning | Hard | 障害への適応 |
| Resource-Constrained | Medium | 制約下でのプランニング |
| Parallel Task Planning | Hard | 並列タスクの識別 |

### Tool Use Benchmark
| タスク | 難易度 | 説明 |
|--------|--------|------|
| Single Tool Selection | Easy | 単一ツール選択 |
| Sequential Tool Use | Medium | 逐次的なツール使用 |
| Nested Tool Calls | Hard | ネストされたツール呼び出し |
| Parallel Tool Execution | Hard | 並列ツール実行 |
| Tool Error Handling | Medium | エラーハンドリング |
| Tool Selection Awareness | Easy | ツール使用判断 |

### Reflection Benchmark
| タスク | 難易度 | 説明 |
|--------|--------|------|
| Error Detection | Medium | エラー検出と修正 |
| Constraint Violation | Medium | 制約違反の検出 |
| Quality Improvement | Hard | 品質改善の反復 |
| Assumption Validation | Hard | 仮定の検証 |
| Progress Recognition | Medium | 進捗の認識 |
| Feedback Integration | Easy | フィードバック統合 |

## 🎓 使用方法

### クイックスタート

```bash
# 1. 環境変数設定
cp .env.example .env
# .envファイルを編集してAPI キーを設定

# 2. Langfuse v3起動
make langfuse-start
# または
docker-compose up -d

# 3. ダッシュボード確認
open http://localhost:3000

# 4. 評価実行
python examples/run_with_langfuse.py

# または Docker で
docker-compose up evaluator
```

### カスタムエージェント評価

```python
from src.evaluator import AgentEvaluator
from src.models import AgentConfig, AgentCapability

agent_config = AgentConfig(
    name="My Agent",
    version="1.0",
    model="gpt-4",
    provider="openai",
    capabilities=[AgentCapability.PLANNING]
)

evaluator = AgentEvaluator(agent_config)
result = await evaluator.evaluate_benchmark(
    benchmark_name="Planning",
    tasks=PlanningBenchmark.get_tasks(),
    agent_executor=my_agent.execute_task
)
```

## 📈 パフォーマンス指標

### 実行時間（目安）
- Planning Benchmark: 2-3分
- Tool Use Benchmark: 2-3分  
- Reflection Benchmark: 2-3分
- **合計**: 約5-10分

### コスト（GPT-4使用時）
- タスクあたり: $0.02-0.05
- 全ベンチマーク: $0.50-1.00

### リソース要件
- メモリ: 512MB以上
- ディスク: 100MB以上
- インターネット接続（API呼び出し）

## 🔄 今後の拡張予定

### 短期（v0.2.0）✅ 完了
- [x] Langfuse統合（デフォルトバックエンド）
- [x] リアルタイムダッシュボード
- [x] LLM-as-a-Judge評価サポート
- [x] Docker完全対応（マルチステージビルド）
- [x] Python 3.12対応

### 次期（v0.3.0）
- [ ] より多くのベンチマーク（WebArena風）
- [ ] Anthropic Claude完全サポート
- [ ] ローカルLLM対応（Ollama）
- [ ] Langfuse v3 ClickHouseパフォーマンス最適化

### 中期（v0.3.0）
- [ ] 安全性評価の強化
- [ ] マルチエージェント評価
- [ ] 継続的ベンチマーク更新
- [ ] パフォーマンス最適化

### 長期（v1.0.0）
- [ ] 完全なWebArena統合
- [ ] SWE-bench統合
- [ ] リアルタイム評価
- [ ] コミュニティベンチマーク

## 🤝 貢献

貢献を歓迎します！詳細は[CONTRIBUTING.md](CONTRIBUTING.md)を参照してください。

### 貢献方法
1. Issueで提案・バグ報告
2. プルリクエスト
3. ドキュメント改善
4. ベンチマーク追加

## 📄 ライセンス

MIT License - 詳細は[LICENSE](LICENSE)を参照

## 🙏 謝辞

このプロジェクトは以下の研究に基づいています：
- IBM Research チーム
- THUDM（AgentBench）
- Meta AI（GAIA）
- CMU（WebArena）
- UC Berkeley（Function-Calling Leaderboard）

## 📞 サポート

- **ドキュメント**: [docs/](docs/)
- **Issue**: GitHub Issues
- **ディスカッション**: GitHub Discussions

---
## 🆕 更新履歴

### v0.2.0 (2025-10-04)
- ✅ Langfuse v3統合（ClickHouse + Redis + MinIO）
- ✅ Python 3.12対応（5-10%高速化）
- ✅ マルチステージDockerビルド
- ✅ リアルタイムトレーシングダッシュボード
- ✅ Docker Compose簡素化（v3がデフォルト）

### v0.1.0 (2025-10-02)
- ✅ 初回リリース
- ✅ Planning, Tool Use, Reflection ベンチマーク
- ✅ JSON/CSV/Markdown/HTMLレポート生成
