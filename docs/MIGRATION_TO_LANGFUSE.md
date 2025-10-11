# Langfuseへの移行計画

## 🎯 目標

Langfuseをデフォルトバックエンドとして採用し、高度なトレーシング・評価機能を提供する。

## 📋 移行フェーズ

### Phase 0: 準備（即時）

**目的**: 既存コードの互換性レイヤー設計

**タスク**:
- [x] 移行計画のドキュメント作成
- [ ] アーキテクチャ設計
- [ ] 互換性レイヤーの設計
- [ ] マイグレーションスクリプトの設計

### Phase 1: Langfuse統合基盤（v0.2.0）

**目的**: Langfuseをデフォルトとして統合、既存APIは維持

**アーキテクチャ変更**:

```
旧アーキテクチャ:
AgentEvaluator → 直接StepResult/TaskResultを記録 → Reporter

新アーキテクチャ:
AgentEvaluator → LangfuseBackend → Langfuse API
                ↓
                CompatibilityLayer → StepResult/TaskResult（互換性）
                                   ↓
                                   Reporter（既存のまま動作）
```

**実装内容**:

1. **依存関係の更新**
```toml
dependencies = [
    "langfuse>=2.0.0",          # メイン依存関係に追加
    "opentelemetry-api>=1.20.0", # トレーシング標準
    "opentelemetry-sdk>=1.20.0",
]
```

2. **Langfuseバックエンドの実装**
- `src/backends/langfuse_backend.py`
- 自動トレーシング
- コスト計算
- メトリクス収集

3. **互換性レイヤーの実装**
- `src/backends/compatibility.py`
- Langfuse Traces → StepResult/TaskResult変換
- 既存のReporter機能をそのまま使用可能

4. **環境変数の追加**
```bash
LANGFUSE_PUBLIC_KEY=pk-lf-...
LANGFUSE_SECRET_KEY=sk-lf-...
LANGFUSE_HOST=http://localhost:3000
```

**タイムライン**: 2週間

### Phase 2: インフラ整備（v0.2.0）

**目的**: Langfuseサーバーのセットアップ

**docker-compose更新**:

```yaml
services:
  # 評価エンジン（既存）
  evaluator:
    environment:
      - LANGFUSE_PUBLIC_KEY=${LANGFUSE_PUBLIC_KEY}
      - LANGFUSE_SECRET_KEY=${LANGFUSE_SECRET_KEY}
      - LANGFUSE_HOST=http://langfuse-server:3000
    depends_on:
      - langfuse-server

  # Langfuseサーバー（新規）
  langfuse-server:
    image: langfuse/langfuse:2
    ports:
      - "3000:3000"
    environment:
      - DATABASE_URL=postgresql://langfuse:langfuse@postgres:5432/langfuse
      - NEXTAUTH_SECRET=${NEXTAUTH_SECRET}
    depends_on:
      - postgres

  # PostgreSQL（新規）
  postgres:
    image: postgres:15-alpine
    environment:
      - POSTGRES_USER=langfuse
      - POSTGRES_PASSWORD=langfuse
      - POSTGRES_DB=langfuse
    volumes:
      - langfuse_db:/var/lib/postgresql/data

volumes:
  langfuse_db:
```

**セットアップスクリプト更新**:
- Langfuseの初期化
- データベースのセットアップ
- 認証キーの生成

**タイムライン**: 1週間

### Phase 3: 評価器のリファクタリング（v0.3.0）

**目的**: Langfuseのネイティブ機能をフル活用

**主要変更**:

1. **デコレータベースのトレーシング**
```python
from langfuse.decorators import observe

class AgentEvaluator:
    @observe(name="evaluate_benchmark")
    async def evaluate_benchmark(self, ...):
        # 自動的にトレース
        pass
    
    @observe(name="evaluate_task", as_type="generation")
    async def evaluate_task(self, ...):
        # LLM呼び出しとして記録
        pass
```

2. **LLM-as-a-Judge統合**
```python
from langfuse.client import Langfuse

langfuse = Langfuse()

# 自動評価
langfuse.score(
    trace_id=trace_id,
    name="task_quality",
    value=score,
    comment=reasoning,
    data_type="NUMERIC"
)
```

3. **データセット管理**
```python
# ベンチマークタスクをLangfuseに登録
dataset = langfuse.create_dataset(
    name="Planning Benchmark v1.0",
    description="Planning capability evaluation"
)

for task in PlanningBenchmark.get_tasks():
    dataset.create_item(
        input=task.input_data,
        expected_output=task.expected_output,
        metadata={"difficulty": task.difficulty}
    )
```

**タイムライン**: 2週間

### Phase 4: レポート機能の拡張（v0.3.0）

**目的**: Langfuseダッシュボードと既存レポートの統合

**実装内容**:

1. **Langfuseダッシュボードへのリンク**
```python
class EvaluationReporter:
    def generate_html_report(self, result):
        # 既存のHTMLレポート
        html = self._generate_base_html(result)
        
        # Langfuseダッシュボードへのリンクを追加
        if result.langfuse_trace_id:
            dashboard_url = f"{LANGFUSE_HOST}/trace/{result.langfuse_trace_id}"
            html += f'<a href="{dashboard_url}">View in Langfuse Dashboard</a>'
        
        return html
```

2. **リアルタイムレポート**
```python
# 評価中にリアルタイムで進捗を確認
print(f"View live progress: {LANGFUSE_HOST}/project/{project_id}")
```

**タイムライン**: 1週間

### Phase 5: ドキュメントとサンプル更新（v0.3.0）

**目的**: ユーザーがスムーズに移行できるようサポート

**更新内容**:

1. **README.md**
- クイックスタートにLangfuseセットアップを含める
- スクリーンショット追加

2. **新しいガイド**
- `docs/LANGFUSE_SETUP.md`
- `docs/LANGFUSE_DASHBOARD.md`
- `docs/LANGFUSE_ADVANCED.md`

3. **サンプルコード更新**
- `examples/langfuse_agent.py`
- `examples/run_with_langfuse.py`
- `examples/custom_evaluation.py`

4. **Jupyter Notebook**
- `notebooks/langfuse_quickstart.ipynb`
- `notebooks/langfuse_advanced.ipynb`

**タイムライン**: 1週間

### Phase 6: レガシーサポート削除（v1.0.0）

**目的**: コードベースの簡素化

**変更内容**:

1. **非推奨マーク**（v0.3.0で開始）
```python
import warnings

class LegacyEvaluator:
    def __init__(self):
        warnings.warn(
            "LegacyEvaluator is deprecated. Use AgentEvaluator with Langfuse.",
            DeprecationWarning,
            stacklevel=2
        )
```

2. **レガシーコード削除**（v1.0.0）
- 手動のStepResult記録コード削除
- 互換性レイヤーの削除
- 簡素化されたアーキテクチャ

**タイムライン**: v1.0.0リリース時

## 📊 マイルストーン

| バージョン | リリース予定 | 主要機能 | ステータス |
|-----------|-------------|---------|-----------|
| v0.2.0 | 2週間後 | Langfuse統合基盤 | 🚧 In Progress |
| v0.3.0 | 1ヶ月後 | ネイティブ機能活用 | 📋 Planned |
| v0.4.0 | 2ヶ月後 | 高度な評価機能 | 📋 Planned |
| v1.0.0 | 3ヶ月後 | 安定版リリース | 📋 Planned |

## 🔄 既存ユーザーの移行パス

### 自動移行（推奨）

```bash
# 移行スクリプトを実行
python scripts/migrate_to_langfuse.py

# 既存の評価結果をLangfuseにインポート
python scripts/import_results_to_langfuse.py \
    --results-dir ./evaluation_results
```

### 手動移行

#### ステップ1: Langfuseのセットアップ

```bash
# docker-composeでLangfuseを起動
docker-compose up -d

# 初期セットアップ
./scripts/setup_langfuse.sh
```

#### ステップ2: 環境変数の設定

```bash
# .envに追加
cat >> .env << EOF
LANGFUSE_PUBLIC_KEY=pk-lf-...
LANGFUSE_SECRET_KEY=sk-lf-...
LANGFUSE_HOST=http://localhost:3000
EOF
```

#### ステップ3: コードの更新

```python
# 旧コード（v0.1.x）
evaluator = AgentEvaluator(agent_config)
result = await evaluator.evaluate_benchmark(...)

# 新コード（v0.2.0+）- 変更不要！
# 自動的にLangfuseを使用
evaluator = AgentEvaluator(agent_config)
result = await evaluator.evaluate_benchmark(...)

# Langfuseダッシュボードで結果を確認
print(f"Dashboard: {LANGFUSE_HOST}/trace/{result.trace_id}")
```

## 🛡️ 互換性保証

### API互換性

**v0.2.0 - v0.3.0**:
- ✅ 既存のAPI（StepResult, TaskResult, BenchmarkResult）は完全に互換
- ✅ 既存のレポート生成機能は動作継続
- ✅ 既存のベンチマークは変更不要

**v1.0.0**:
- ⚠️ 一部のレガシーAPIは削除
- ✅ 移行ツールとガイドを提供
- ✅ 3ヶ月の移行期間

### データ互換性

- ✅ 既存の評価結果はインポート可能
- ✅ JSON/CSVレポートは引き続き生成可能
- ✅ Langfuseからエクスポート可能

## 🚀 新機能（Langfuseベースの恩恵）

### 即座に利用可能（v0.2.0）

1. **リアルタイムダッシュボード**
   - 評価の進捗をリアルタイム表示
   - インタラクティブなトレース探索
   - チーム全体での共有

2. **自動コスト追跡**
   - モデル別のコスト自動計算
   - ユーザー/セッション別の集計
   - 予算アラート

3. **詳細なトレーシング**
   - ネストされたLLM呼び出し
   - ツール使用の可視化
   - ボトルネック分析

### 段階的に追加（v0.3.0+）

4. **LLM-as-a-Judge**
   - 自動品質評価
   - カスタム評価関数
   - 評価の一元管理

5. **データセット管理**
   - Web UIでベンチマーク管理
   - バージョニング
   - チーム間共有

6. **A/Bテスト**
   - モデル比較
   - プロンプト比較
   - パラメータ最適化

## 📝 Breaking Changes

### v0.2.0（破壊的変更なし）

- ✅ 完全に後方互換
- ℹ️ Langfuseが必須依存関係になる

### v0.3.0（最小限の変更）

- ⚠️ 一部の内部APIが変更（通常のユーザーには影響なし）
- ℹ️ 非推奨警告の追加

### v1.0.0（クリーンアップ）

- ❌ レガシーAPI削除（非推奨期間: 3ヶ月）
- ❌ 手動StepResult記録のサポート終了
- ℹ️ 移行ツール提供

## 🔧 トラブルシューティング

### Langfuseへ接続できない

```bash
# Langfuseサーバーの状態確認
docker-compose ps langfuse-server

# ログ確認
docker-compose logs langfuse-server

# 再起動
docker-compose restart langfuse-server
```

### 既存の評価結果が見えない

```bash
# インポートスクリプト実行
python scripts/import_results_to_langfuse.py \
    --results-dir ./evaluation_results \
    --project-id your-project-id
```

### パフォーマンスが遅い

```yaml
# docker-compose.ymlでリソース増量
services:
  postgres:
    deploy:
      resources:
        limits:
          memory: 2G
```

## 📞 サポート

- **ドキュメント**: `docs/LANGFUSE_*.md`
- **Issue**: GitHub Issues
- **移行サポート**: 専用Issueテンプレート提供

## 🎉 期待される改善

- ⚡ 開発速度 **2-3倍**（自動トレーシング）
- 📊 可視性 **5-10倍**（ダッシュボード）
- 💰 コスト把握 **自動化**
- 🤝 チーム協業 **大幅改善**
- 🔍 デバッグ時間 **50%削減**
