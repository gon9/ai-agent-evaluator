# Langfuse統合の検討

## 概要

Langfuseは、LLMアプリケーションのオブザーバビリティと評価のためのオープンソースプラットフォームです。現在の自前実装とLangfuse統合について、メリット・デメリットを比較検討します。

## Langfuseとは

- **公式サイト**: https://langfuse.com/
- **GitHub**: https://github.com/langfuse/langfuse
- **ライセンス**: MIT（オープンソース）
- **主要機能**:
  - トレーシング（Traces, Spans, Events）
  - 評価（Evaluations, Scores, Annotations）
  - プロンプト管理
  - データセット管理
  - コスト追跡
  - レイテンシ分析
  - ダッシュボード

## メリット

### 1. 強力なトレーシング機能 ⭐⭐⭐⭐⭐

**現状の課題**: 手動でStepResultを記録する必要がある

**Langfuseの利点**:
```python
from langfuse.decorators import observe

@observe()  # 自動でトレーシング
async def execute_task(self, task: EvaluationTask):
    # 自動的にすべてのLLM呼び出し、レイテンシ、コストを記録
    response = await self.client.chat.completions.create(...)
    return response
```

- **自動計測**: LLM呼び出しを自動検出・記録
- **ネストされたトレース**: 複雑なエージェントフローを階層的に記録
- **OpenTelemetry対応**: 標準的なトレーシング規格

### 2. リアルタイムダッシュボード ⭐⭐⭐⭐⭐

**現状の課題**: HTMLレポートは事後生成のみ

**Langfuseの利点**:
- リアルタイムでトレースを可視化
- インタラクティブなUI（フィルタ、検索、ドリルダウン）
- チーム全体で結果を共有可能
- セッション・ユーザー単位の分析

### 3. 評価機能の統合 ⭐⭐⭐⭐

**現状の課題**: 評価ロジックを全て自前実装

**Langfuseの利点**:
```python
from langfuse import Langfuse

langfuse = Langfuse()

# LLM-as-a-Judgeを簡単に実装
langfuse.score(
    trace_id=trace.id,
    name="quality",
    value=0.8,
    comment="Good response"
)
```

- **LLM-as-a-Judge**: 自動評価のビルトインサポート
- **人間アノテーション**: UI上で評価を追加
- **カスタム評価**: 独自の評価関数を統合可能
- **評価履歴**: すべての評価を一元管理

### 4. データセット管理 ⭐⭐⭐⭐

**現状の課題**: ベンチマークタスクがコード内にハードコード

**Langfuseの利点**:
- Web UIでデータセットを管理
- データセットのバージョニング
- チーム間でデータセットを共有
- インポート/エクスポート機能

### 5. コスト追跡 ⭐⭐⭐⭐⭐

**現状の課題**: トークン数を手動計算、コスト計算は未実装

**Langfuseの利点**:
- 自動でトークン数とコストを計算
- プロバイダ別の料金テーブル
- ユーザー/セッション単位のコスト分析
- 予算アラート

### 6. セルフホスト可能 ⭐⭐⭐⭐

**Langfuseの利点**:
- Dockerで簡単にセルフホスト
- データを自社環境に保持
- プライバシーとセキュリティを完全管理
- クラウド版も利用可能

### 7. エコシステム統合 ⭐⭐⭐⭐⭐

**Langfuseの利点**:
- LangChain統合
- LlamaIndex統合
- OpenAI SDK統合
- Anthropic Claude統合
- OpenTelemetry標準対応

## デメリット

### 1. 追加の依存関係 ⭐

**課題**:
```toml
dependencies = [
    # ... 既存の依存関係
    "langfuse>=2.0.0",  # 追加
]
```

- パッケージサイズの増加
- 依存関係の複雑化
- バージョン管理の増加

**対策**: オプション依存関係として提供

### 2. インフラの複雑化 ⭐⭐

**課題**:
- Langfuseサーバーの立ち上げが必要（セルフホスト時）
- PostgreSQL, Redis などのミドルウェアが必要
- docker-compose が複雑化

**現状**:
```yaml
services:
  evaluator:
    build: .
```

**Langfuse統合後**:
```yaml
services:
  evaluator:
    build: .
    depends_on:
      - langfuse
  
  langfuse:
    image: langfuse/langfuse
    depends_on:
      - postgres
      - redis
  
  postgres:
    image: postgres:15
  
  redis:
    image: redis:7
```

**対策**: クラウド版Langfuseを利用（無料プランあり）

### 3. 学習曲線 ⭐⭐

**課題**:
- Langfuseのコンセプト理解が必要（Trace, Span, Generation, Score）
- Web UIの使い方を学ぶ必要
- 既存コードのリファクタリングが必要

**対策**: 段階的な移行、詳細なドキュメント提供

### 4. 外部サービス依存 ⭐⭐

**課題**:
- クラウド版使用時はLangfuseのサービス可用性に依存
- ネットワーク接続が必要
- APIレート制限の可能性

**対策**: セルフホスト版の利用

### 5. 既存コードの大幅な変更 ⭐⭐⭐

**課題**:
```python
# 現状
step = StepResult(
    step_number=1,
    action="reasoning",
    input_data=...,
    output=...,
    tokens_used=...,
)
steps.append(step)

# Langfuse統合後
@observe()  # デコレータベース
async def execute_step(...):
    # トレーシングは自動
    pass
```

- 既存のStepResult/TaskResultモデルとの整合性
- レポート生成ロジックの変更
- テストの更新

## 統合戦略の提案

### オプション1: ハイブリッドアプローチ（推奨）⭐⭐⭐⭐⭐

**戦略**: Langfuseをオプション機能として統合

```python
# pyproject.toml
[project.optional-dependencies]
langfuse = [
    "langfuse>=2.0.0",
]

# 使用方法
class AgentEvaluator:
    def __init__(
        self,
        agent_config: AgentConfig,
        use_langfuse: bool = False,  # オプション
        langfuse_config: Optional[dict] = None,
    ):
        self.use_langfuse = use_langfuse
        if use_langfuse:
            from langfuse import Langfuse
            self.langfuse = Langfuse(**langfuse_config)
        else:
            self.langfuse = None
```

**メリット**:
- ✅ 既存機能を壊さない
- ✅ ユーザーが選択可能
- ✅ 段階的な移行が可能
- ✅ 依存関係の追加はオプション

**実装例**:
```python
# Langfuse無しで実行（現状通り）
evaluator = AgentEvaluator(agent_config)

# Langfuse有効化
evaluator = AgentEvaluator(
    agent_config,
    use_langfuse=True,
    langfuse_config={
        "public_key": "pk-lf-...",
        "secret_key": "sk-lf-...",
    }
)
```

### オプション2: Langfuse完全移行 ⭐⭐⭐

**戦略**: Langfuseをメインのバックエンドとして採用

**メリット**:
- ✅ 最大限の機能活用
- ✅ コードベースの簡素化
- ✅ 業界標準ツールの使用

**デメリット**:
- ❌ 既存ユーザーへの影響大
- ❌ Breaking change
- ❌ インフラ要件の増加

### オプション3: 現状維持 + 改善 ⭐⭐

**戦略**: 自前実装を継続、Langfuseの良い部分だけ参考にする

**メリット**:
- ✅ 依存関係なし
- ✅ 完全なコントロール
- ✅ 軽量

**デメリット**:
- ❌ 機能開発の負担
- ❌ エコシステム統合の欠如
- ❌ 車輪の再発明

## 推奨実装計画

### フェーズ1: オプション統合（v0.2.0）

```python
# src/integrations/__init__.py
from typing import Optional
from .langfuse_integration import LangfuseIntegration

def get_tracing_backend(backend: str = "native") -> Optional[object]:
    """Get tracing backend."""
    if backend == "langfuse":
        return LangfuseIntegration()
    return None
```

**タスク**:
- [ ] Langfuseをオプション依存関係として追加
- [ ] LangfuseIntegrationクラスの実装
- [ ] デコレータベースのトレーシングサポート
- [ ] ドキュメント作成
- [ ] サンプルコード追加

### フェーズ2: 評価機能統合（v0.3.0）

**タスク**:
- [ ] Langfuse Scores APIの統合
- [ ] LLM-as-a-Judge評価の実装
- [ ] データセット管理の統合
- [ ] Web UIとの連携

### フェーズ3: 完全統合（v1.0.0）

**タスク**:
- [ ] デフォルトバックエンドをLangfuseに変更
- [ ] ネイティブ実装をレガシーとしてマーク
- [ ] 移行ガイドの作成

## コード例: Langfuse統合

### 基本的な統合

```python
# src/integrations/langfuse_integration.py
from typing import Any, Dict, List, Optional
from langfuse.decorators import observe, langfuse_context
from langfuse import Langfuse

class LangfuseIntegration:
    """Langfuse integration for tracing and evaluation."""
    
    def __init__(self, config: Optional[Dict[str, str]] = None):
        """Initialize Langfuse client."""
        self.client = Langfuse(**(config or {}))
    
    @observe(as_type="generation")
    async def trace_llm_call(
        self,
        model: str,
        messages: List[Dict],
        **kwargs
    ) -> Any:
        """Trace LLM call with Langfuse."""
        # LLM呼び出しは自動的にトレース
        langfuse_context.update_current_observation(
            model=model,
            input=messages,
            metadata=kwargs,
        )
        
        # 実際のLLM呼び出し
        response = await self._call_llm(model, messages, **kwargs)
        
        langfuse_context.update_current_observation(
            output=response,
            usage={
                "input": response.usage.prompt_tokens,
                "output": response.usage.completion_tokens,
                "total": response.usage.total_tokens,
            }
        )
        
        return response
```

### エージェントでの使用

```python
# examples/langfuse_agent.py
from langfuse.decorators import observe
from src.integrations.langfuse_integration import LangfuseIntegration

class LangfuseAgent:
    """Agent with Langfuse tracing."""
    
    def __init__(self):
        self.langfuse = LangfuseIntegration()
    
    @observe(name="execute_task")
    async def execute_task(
        self,
        task: EvaluationTask
    ) -> Tuple[List[StepResult], Any]:
        """Execute task with automatic tracing."""
        
        # すべてのステップが自動的にトレース
        result = await self._process_task(task)
        
        # スコアを追加
        langfuse_context.score_current_trace(
            name="task_success",
            value=1.0 if result.success else 0.0,
        )
        
        return result
```

## docker-compose 例

```yaml
# docker-compose.langfuse.yml
version: '3.8'

services:
  evaluator:
    build: .
    environment:
      - LANGFUSE_PUBLIC_KEY=${LANGFUSE_PUBLIC_KEY}
      - LANGFUSE_SECRET_KEY=${LANGFUSE_SECRET_KEY}
      - LANGFUSE_HOST=http://langfuse:3000
      - USE_LANGFUSE=true
    depends_on:
      - langfuse

  langfuse:
    image: langfuse/langfuse:latest
    environment:
      - DATABASE_URL=postgresql://postgres:postgres@postgres:5432/langfuse
      - NEXTAUTH_URL=http://localhost:3000
      - NEXTAUTH_SECRET=your-secret-key
    ports:
      - "3000:3000"
    depends_on:
      - postgres

  postgres:
    image: postgres:15
    environment:
      - POSTGRES_USER=postgres
      - POSTGRES_PASSWORD=postgres
      - POSTGRES_DB=langfuse
    volumes:
      - postgres_data:/var/lib/postgresql/data

volumes:
  postgres_data:
```

## 結論と推奨事項

### 総合評価

| 項目 | 自前実装 | Langfuse統合 |
|------|---------|-------------|
| 実装コスト | ⭐⭐ | ⭐⭐⭐⭐ |
| 機能の豊富さ | ⭐⭐ | ⭐⭐⭐⭐⭐ |
| 保守性 | ⭐⭐⭐ | ⭐⭐⭐⭐ |
| 依存関係 | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ |
| 学習曲線 | ⭐⭐⭐⭐ | ⭐⭐⭐ |
| エコシステム | ⭐⭐ | ⭐⭐⭐⭐⭐ |

### 推奨: ハイブリッドアプローチ

**理由**:
1. ✅ 既存ユーザーへの影響を最小化
2. ✅ 新規ユーザーにLangfuseの利点を提供
3. ✅ 段階的な移行が可能
4. ✅ 柔軟性が高い

**次のステップ**:
1. v0.2.0でLangfuseをオプション統合として実装
2. ドキュメントとサンプルコードを充実
3. コミュニティのフィードバックを収集
4. v0.3.0以降で段階的に機能を拡張

## 参考リンク

- [Langfuse公式ドキュメント](https://langfuse.com/docs)
- [Langfuse GitHub](https://github.com/langfuse/langfuse)
- [OpenAI Cookbook: Evaluating Agents with Langfuse](https://cookbook.openai.com/examples/agents_sdk/evaluate_agents)
- [Langfuse Python SDK](https://langfuse.com/docs/sdk/python)
