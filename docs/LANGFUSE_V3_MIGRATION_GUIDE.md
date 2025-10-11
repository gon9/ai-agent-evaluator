# Langfuse v3 + ClickHouse 移行ガイド

このガイドでは、Langfuse v2からv3への移行を**段階的に理解しながら**進めます。

---

## 📚 第1章: なぜClickHouseが必要なのか？

### Langfuse v2の構成（現在）

```
┌─────────────────────────────────────────┐
│  Langfuse v2 Server                     │
│  ┌───────────────────────────────────┐  │
│  │ Next.js                           │  │
│  │ (Web UI + API)                    │  │
│  └───────────┬───────────────────────┘  │
│              │                          │
│              ▼                          │
│  ┌───────────────────────────────────┐  │
│  │ PostgreSQL                        │  │
│  │ - ユーザー情報                    │  │
│  │ - トレースデータ                  │  │
│  │ - 評価データ                      │  │
│  │ - すべてを保存                    │  │
│  └───────────────────────────────────┘  │
└─────────────────────────────────────────┘
```

**問題点**:
- 📈 トレースデータが増えるとPostgreSQLが遅くなる
- 🔍 大量のトレース検索・集計が苦手
- 💾 ストレージ効率が悪い

---

### Langfuse v3の構成（移行先）

```
┌─────────────────────────────────────────────────────┐
│  Langfuse v3 Server                                 │
│  ┌───────────────────────────────────────────────┐  │
│  │ Next.js (Web UI + API)                        │  │
│  └─────┬─────────────────────┬───────────────────┘  │
│        │                     │                      │
│        ▼                     ▼                      │
│  ┌──────────────┐      ┌──────────────────────┐    │
│  │ PostgreSQL   │      │ ClickHouse           │    │
│  │              │      │                      │    │
│  │ - ユーザー   │      │ - トレースデータ     │    │
│  │ - プロジェクト│      │ - イベントログ       │    │
│  │ - 設定       │      │ - 高速検索・集計     │    │
│  │              │      │ - カラム型DB         │    │
│  └──────────────┘      └──────────────────────┘    │
└─────────────────────────────────────────────────────┘
```

**改善点**:
- ✅ **PostgreSQL**: 設定・ユーザー情報などマスターデータ専用
- ✅ **ClickHouse**: トレース・イベントなど大量データ専用
- 🚀 **10-100倍高速**: 大量トレースの検索・集計
- 💾 **ストレージ効率**: カラム型圧縮で50-70%削減

---

## 🎓 第2章: ClickHouseとは？

### ClickHouseの特徴

**ClickHouse** = 超高速な**カラム型データベース**

#### 従来のデータベース（行指向）vs ClickHouse（列指向）

```
【行指向 (PostgreSQL)】
Row 1: [id=1, name="Alice", age=25, city="Tokyo"]
Row 2: [id=2, name="Bob",   age=30, city="Osaka"]
Row 3: [id=3, name="Carol", age=28, city="Tokyo"]

→ 1行ずつ保存
→ 「nameを全件取得」でも全カラム読み込み

【列指向 (ClickHouse)】
id:   [1, 2, 3]
name: ["Alice", "Bob", "Carol"]
age:  [25, 30, 28]
city: ["Tokyo", "Osaka", "Tokyo"]

→ 列ごとに保存
→ 「nameを全件取得」はname列だけ読み込み
→ 圧縮効率が高い
```

#### なぜトレースに最適？

```python
# トレースデータの特徴
trace = {
    "id": "abc123",
    "timestamp": "2025-10-03T07:00:00Z",
    "model": "gpt-4",
    "tokens": 1000,
    "cost": 0.02,
    # ... 他20個のフィールド
}

# よくあるクエリ
"過去1時間のgpt-4の平均トークン数は？"
→ 必要なのは: timestamp, model, tokens の3列だけ

# ClickHouseの強み
✅ 必要な列だけ読み込む → 超高速
✅ 時系列データに最適 → トレースは時系列
✅ 集計クエリが超高速 → AVG, SUM, COUNT
```

---

## 🔧 第3章: セットアップ手順

### 3.1 現在の構成確認

現在のdocker-compose.yml:

```yaml
services:
  postgres:
    image: postgres:15-alpine
    # ユーザー・トレース全て保存

  langfuse-server:
    image: langfuse/langfuse:2
    # PostgreSQLのみ使用
```

### 3.2 v3への移行（段階的）

#### ステップ1: ClickHouseの追加

```yaml
services:
  # 新規追加！
  clickhouse:
    image: clickhouse/clickhouse-server:latest
    environment:
      - CLICKHOUSE_DB=langfuse
      - CLICKHOUSE_USER=langfuse
      - CLICKHOUSE_PASSWORD=langfuse
    ports:
      - "8123:8123"  # HTTP API
      - "9000:9000"  # ネイティブプロトコル
    volumes:
      - clickhouse-data:/var/lib/clickhouse
```

**説明**:
- `8123`: HTTP APIポート（Langfuseが使用）
- `9000`: ClickHouseネイティブプロトコル（高速）
- `volumes`: データ永続化

#### ステップ2: PostgreSQLはそのまま

```yaml
  postgres:
    image: postgres:15-alpine
    # 変更なし
    # ユーザー・設定データ用
```

#### ステップ3: Langfuse v3に更新

```yaml
  langfuse-server:
    image: langfuse/langfuse:latest  # v2 → latest(v3)
    environment:
      # PostgreSQL（既存）
      - DATABASE_URL=postgresql://langfuse:langfuse@postgres:5432/langfuse
      
      # ClickHouse（新規追加！）
      - CLICKHOUSE_URL=http://clickhouse:8123
      - CLICKHOUSE_USER=langfuse
      - CLICKHOUSE_PASSWORD=langfuse
      - CLICKHOUSE_DATABASE=langfuse
      
      # その他（既存）
      - NEXTAUTH_URL=http://localhost:3000
      - NEXTAUTH_SECRET=your-secret-key
```

**重要な環境変数**:

| 変数名 | 用途 | 必須 |
|--------|------|------|
| `DATABASE_URL` | PostgreSQL接続（ユーザー・設定） | ✅ |
| `CLICKHOUSE_URL` | ClickHouse接続（トレース） | ✅ v3では必須 |
| `CLICKHOUSE_USER` | ClickHouseユーザー名 | ✅ |
| `CLICKHOUSE_PASSWORD` | ClickHouseパスワード | ✅ |
| `CLICKHOUSE_DATABASE` | ClickHouseデータベース名 | ✅ |

---

## 📊 第4章: データの流れ

### リクエストの流れ

```
┌─────────────────────────────────────────────────────┐
│  1. トレース作成リクエスト                          │
│                                                     │
│  Python Client (v3)                                 │
│  ↓ trace = client.trace(name="test")               │
│                                                     │
├─────────────────────────────────────────────────────┤
│  2. Langfuse Server (v3)                            │
│                                                     │
│  ┌─────────────────────────────────────┐            │
│  │ API Endpoint                        │            │
│  │ POST /api/public/ingestion          │            │
│  └────────┬────────────────────────────┘            │
│           │                                         │
│           ├──→ PostgreSQL                           │
│           │    - トレースメタデータ                 │
│           │    - ユーザー紐付け                     │
│           │                                         │
│           └──→ ClickHouse                           │
│                - トレース詳細データ                 │
│                - イベントログ                       │
│                - タイムスタンプ                     │
└─────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────┐
│  3. ダッシュボードでの検索・表示                    │
│                                                     │
│  Web UI: "過去1時間のトレースを表示"               │
│  ↓                                                  │
│                                                     │
│  Langfuse Server                                    │
│  ┌─────────────────────────────────────┐            │
│  │ トレース一覧取得                    │            │
│  └────────┬────────────────────────────┘            │
│           │                                         │
│           ├──→ PostgreSQL                           │
│           │    SELECT * FROM projects WHERE ...     │
│           │    （プロジェクト情報取得）             │
│           │                                         │
│           └──→ ClickHouse                           │
│                SELECT * FROM traces                 │
│                WHERE timestamp > now() - 1h         │
│                ORDER BY timestamp DESC              │
│                （超高速！）                         │
└─────────────────────────────────────────────────────┘
```

---

## 🎯 第5章: Python クライアントの違い

### Langfuse v2クライアント（現在）

```python
from langfuse import Langfuse

client = Langfuse(
    public_key="pk-lf-xxx",
    secret_key="sk-lf-xxx",
    host="http://localhost:3000"
)

# 手動でトレース作成
trace = client.trace(name="test")
trace.generation(name="llm_call", input="Hello", output="Hi")
client.flush()  # 手動で送信
```

### Langfuse v3クライアント（移行後）

```python
from langfuse import Langfuse
from langfuse.decorators import observe  # 新機能！

client = Langfuse(
    public_key="pk-lf-xxx",
    secret_key="sk-lf-xxx",
    host="http://localhost:3000"
)

# デコレータで自動トレーシング（v3の目玉機能）
@observe()
def my_function(text: str):
    response = openai.chat.completions.create(
        model="gpt-4",
        messages=[{"role": "user", "content": text}]
    )
    return response.choices[0].message.content

# 関数を呼ぶだけで自動的にトレース！
result = my_function("Hello")
# flush不要、自動バッチ送信
```

**v3の新機能**:
- ✅ `@observe()` デコレータで自動トレーシング
- ✅ 自動バッチ送信（パフォーマンス向上）
- ✅ 非同期サポート強化
- ✅ TypeScript型定義改善

---

## ⚠️ 第6章: 移行時の注意点

### 破壊的変更

1. **ClickHouse必須**
   - v2: PostgreSQLのみでOK
   - v3: ClickHouseなしでは起動しない

2. **環境変数の追加**
   - `CLICKHOUSE_URL`などが必須

3. **データ移行が必要**
   - v2のPostgreSQLトレース → v3のClickHouseに移行

### 互換性

| 項目 | v2 | v3 | 互換性 |
|------|----|----|--------|
| Python クライアント | 2.x | 3.x | ⚠️ 一部非互換 |
| REST API | v1 | v1 | ✅ 互換 |
| データベース | PostgreSQL | PostgreSQL + ClickHouse | ❌ 移行必要 |

---

## 🚀 次のステップ

このガイドを理解したら、実際のセットアップに進みます：

1. ✅ v2とv3の違いを理解 → **完了！**
2. ⏭️ docker-compose.ymlを更新
3. ⏭️ ClickHouseを起動・確認
4. ⏭️ Langfuse v3サーバーを起動
5. ⏭️ Pythonクライアントをv3に更新
6. ⏭️ 動作確認

---

## 📚 参考リンク

- [Langfuse v3 Announcement](https://langfuse.com/changelog/2024-11-13-launch-week-v3)
- [ClickHouse Documentation](https://clickhouse.com/docs)
- [Migration Guide](https://langfuse.com/docs/deployment/self-host/upgrade-guides/v2-to-v3)

---

**次ページ**: 実際のセットアップ手順（docker-compose.yml作成）

準備はできましたか？ 🎓
