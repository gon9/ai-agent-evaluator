# Contributing to AI Agent Evaluator

AI Agent Evaluatorへの貢献を歓迎します！このドキュメントでは、プロジェクトに貢献する方法を説明します。

## 貢献の方法

### バグ報告

バグを見つけた場合：

1. GitHubのIssuesで既存のバグ報告を確認
2. 新しいIssueを作成し、以下を含める：
   - バグの詳細な説明
   - 再現手順
   - 期待される動作
   - 実際の動作
   - 環境情報（OS、Pythonバージョンなど）

### 機能提案

新機能の提案：

1. GitHubのIssuesで提案を作成
2. 以下を含める：
   - 機能の説明
   - ユースケース
   - 実装のアイデア（あれば）

### プルリクエスト

コードの貢献：

1. リポジトリをフォーク
2. 機能ブランチを作成（`git checkout -b feature/amazing-feature`）
3. 変更をコミット（`git commit -m 'Add amazing feature'`）
4. ブランチにプッシュ（`git push origin feature/amazing-feature`）
5. プルリクエストを作成

## 開発環境のセットアップ

```bash
# リポジトリをクローン
git clone <your-fork-url>
cd ai-agent-evaluator

# uvで依存関係をインストール
uv pip install -e ".[dev]"

# 環境変数の設定
cp .env.example .env
# .envを編集してAPIキーを設定
```

## コーディング規約

### Python コードスタイル

- **フォーマッター**: Black（line-length: 100）
- **リンター**: Ruff
- **型チェック**: mypy

```bash
# コードフォーマット
make format

# リンター実行
make lint
```

### コミットメッセージ

明確で説明的なコミットメッセージを使用：

```
feat: Add new benchmark for safety evaluation
fix: Correct score calculation in evaluator
docs: Update README with installation steps
test: Add tests for reflection benchmark
refactor: Simplify report generation logic
```

プレフィックス：
- `feat`: 新機能
- `fix`: バグ修正
- `docs`: ドキュメント
- `test`: テスト
- `refactor`: リファクタリング
- `style`: コードスタイル
- `chore`: その他

## テスト

### テストの実行

```bash
# 全テストを実行
make test

# または
pytest tests/ -v
```

### 新しいテストの追加

新機能には必ずテストを追加：

```python
# tests/test_new_feature.py
import pytest
from src.new_module import NewClass

def test_new_feature():
    """Test description."""
    obj = NewClass()
    result = obj.do_something()
    assert result == expected_value
```

## ベンチマークの追加

新しいベンチマークを追加する場合：

1. `src/benchmarks/`に新ファイルを作成
2. ベンチマーククラスを実装
3. `get_tasks()`メソッドでタスクリストを返す
4. `src/benchmarks/__init__.py`でエクスポート
5. テストを追加
6. ドキュメントを更新

例：

```python
# src/benchmarks/memory.py
from typing import List
from ..models import AgentCapability, EvaluationTask

class MemoryBenchmark:
    """Memory capability benchmark."""
    
    @staticmethod
    def get_tasks() -> List[EvaluationTask]:
        return [
            EvaluationTask(
                task_id="mem_001",
                name="Short-term Memory",
                description="Test short-term memory retention",
                capability=AgentCapability.MEMORY,
                difficulty="easy",
                input_data={"context": "..."},
                max_steps=5,
            ),
            # ... more tasks
        ]
```

## ドキュメント

ドキュメントの改善も重要な貢献です：

- コードコメントの追加・改善
- docstringの追加
- `docs/`配下のMarkdownファイルの更新
- README.mdの改善
- サンプルコードの追加

### Docstring スタイル

Google スタイルを使用：

```python
def evaluate_task(self, task: EvaluationTask) -> TaskResult:
    """Evaluate agent on a single task.
    
    Args:
        task: The evaluation task to run
        
    Returns:
        TaskResult with evaluation results
        
    Raises:
        ValueError: If task is invalid
    """
    pass
```

## プルリクエストのチェックリスト

プルリクエストを作成する前に：

- [ ] テストがすべてパス
- [ ] 新機能にはテストを追加
- [ ] コードフォーマット済み（`make format`）
- [ ] リンターチェック済み（`make lint`）
- [ ] ドキュメント更新済み
- [ ] コミットメッセージが適切
- [ ] 変更が最小限で焦点が絞られている

## レビュープロセス

1. プルリクエストが作成されると、メンテナーがレビュー
2. 必要に応じて修正を依頼
3. 承認後、mainブランチにマージ

## コミュニティガイドライン

- 敬意を持って対応する
- 建設的なフィードバックを心がける
- 初心者にも優しく
- 多様性を尊重する

## ライセンス

貢献することで、あなたのコントリビューションがMITライセンスの下でライセンスされることに同意したものとみなされます。

## 質問がある場合

- GitHubのIssuesで質問
- ディスカッションを開始

貢献をお待ちしています！🎉
