# Langfuse APIキーの取得方法

このガイドでは、Langfuse APIキーの取得方法を説明します。

---

## 🔐 重要なポイント

### ❌ よくある誤解

```
Q: 別のプロジェクトで使っているLangfuseキーを流用できますか？
A: NO - 各Langfuseインスタンスは独立しています
```

**理由**:
- セルフホストとクラウドは完全に別のシステム
- 異なるセルフホストインスタンス間でもキーは共有不可
- キーは各インスタンスのデータベースに紐づく

---

## 📍 シナリオ別ガイド

### シナリオ1: ローカルでセルフホスト（推奨）

#### ステップ1: Langfuseサーバーを起動

```bash
# キーは不要！まず起動
cd /Users/gon9a/workspace/ai_agent/ai-agent-evaluator
docker-compose up -d langfuse-server postgres
```

または

```bash
./scripts/setup_langfuse.sh
```

#### ステップ2: ダッシュボードにアクセス

```bash
open http://localhost:3000
```

初回アクセス時の画面:
```
┌─────────────────────────────────┐
│  Welcome to Langfuse            │
│                                 │
│  [ Create Account ]             │
│                                 │
│  Email: ___________             │
│  Password: ________             │
│  [ Sign Up ]                    │
└─────────────────────────────────┘
```

#### ステップ3: アカウントとプロジェクトを作成

1. **アカウント作成**
   - Email: あなたのメールアドレス
   - Password: 任意のパスワード
   - 「Sign Up」をクリック

2. **プロジェクト作成**
   ```
   Project Name: AI Agent Evaluator
   Description: Evaluation framework for AI agents
   ```

#### ステップ4: APIキーを取得

プロジェクト作成後、自動的にキーが表示されます：

```
┌─────────────────────────────────────────┐bui
│                                         │
│  Public Key:                            │
│  pk-lf-1234567890abcdef...              │
│  [Copy]                                 │
│                                         │
│  Secret Key:                            │
│  sk-lf-abcdef1234567890...              │
│  [Copy]                                 │
│                                         │
│  ⚠️ Save these keys now!                │
│  Secret key won't be shown again.       │
└─────────────────────────────────────────┘
```

または、Settings → API Keysから後で確認・再発行可能：

```
Dashboard → Settings → API Keys → Create new key pair
```

#### ステップ5: .envファイルに設定

```bash
# .envファイルを編集
nano .env

# または
code .env
```

```shell
# 取得したキーを貼り付け
LANGFUSE_PUBLIC_KEY=pk-lf-1234567890abcdef...
LANGFUSE_SECRET_KEY=sk-lf-abcdef1234567890...
LANGFUSE_HOST=http://localhost:3000
```

#### ステップ6: 動作確認

```bash
# テスト実行
python examples/simple_test.py

# Langfuseが有効なら、このメッセージが表示されません：
# ⚠ Langfuse credentials not found
```

---

### シナリオ2: Langfuse Cloud使用

#### ステップ1: Cloudアカウント作成

以下のいずれかにアクセス：
- **US**: https://us.cloud.langfuse.com
- **EU**: https://cloud.langfuse.com

#### ステップ2: プロジェクト作成とキー取得

1. Sign Upでアカウント作成
2. Create Projectでプロジェクト作成
3. Settings → API Keys でキーを取得

#### ステップ3: .envに設定

```shell
LANGFUSE_PUBLIC_KEY=pk-lf-your-cloud-key...
LANGFUSE_SECRET_KEY=sk-lf-your-cloud-secret...
LANGFUSE_HOST=https://us.cloud.langfuse.com  # またはEU版
```

**注意**: クラウド版は有料プランがあります
- Free tier: 50k observations/month
- Pro/Enterprise: 制限なし

---

### シナリオ3: 既存のセルフホストインスタンスを使用

別のプロジェクト（例: `ai-agent-chat-carrer-csl`）で既にLangfuseを起動している場合：

#### オプションA: 同じインスタンスを共有

```shell
# 同じキーを使用（同じLangfuseインスタンスなら可能）
LANGFUSE_PUBLIC_KEY=pk-lf-189714aa-04a4-4bfe-80ee-33bbb9d39a8c
LANGFUSE_SECRET_KEY=sk-lf-8aac227c-7fe7-499a-b7a5-5c9692788d1e
LANGFUSE_HOST=http://langfuse-server:3000  # Dockerネットワーク経由

# または
LANGFUSE_HOST=http://localhost:3000  # 別プロジェクトのLangfuseポート
```

**メリット**:
- セットアップ不要
- 既存のダッシュボードで全プロジェクトを一元管理

**デメリット**:
- プロジェクト間でデータが混ざる
- 別プロジェクトのLangfuseが停止すると使えない

#### オプションB: 新しいプロジェクトを作成

既存のLangfuseダッシュボードで：

```
Settings → Projects → Create New Project
→ 新しいキーペアが発行される
```

これにより、同じLangfuseインスタンス内で複数プロジェクトを分離できます。

#### オプションC: 完全に独立したインスタンス

このプロジェクト専用のLangfuseを起動：

```bash
# このプロジェクト専用
docker-compose up -d

# 別のポートで起動する場合
# docker-compose.ymlのポート設定を変更
ports:
  - "3001:3000"  # 3001に変更
```

---

## 🎯 推奨設定（プロジェクトごと）

### ローカル開発の場合

```
ai-agent-evaluator/
├── docker-compose.yml  # 専用Langfuseインスタンス
└── .env
    └── LANGFUSE_HOST=http://localhost:3000

ai-agent-chat-carrer-csl/
├── docker-compose.yml  # 別のLangfuseインスタンス  
└── .env
    └── LANGFUSE_HOST=http://localhost:3001  # 異なるポート
```

### 本番環境の場合

```
全プロジェクト共通:
└── Langfuse Cloud
    └── https://us.cloud.langfuse.com
        ├── Project: AI Agent Evaluator
        ├── Project: Career Counseling Agent
        └── Project: ...
```

---

## 🔧 トラブルシューティング

### エラー1: "Langfuse credentials not found"

```bash
# 原因: .envファイルがない、またはキーが設定されていない

# 解決策1: .envファイルを確認
cat .env | grep LANGFUSE

# 解決策2: .env.exampleからコピー
cp .env.example .env
# その後、キーを設定
```

### エラー2: "Failed to connect to Langfuse"

```bash
# 原因: Langfuseサーバーが起動していない

# 解決策: サーバー状態を確認
docker-compose ps

# 起動していない場合
docker-compose up -d langfuse-server postgres

# ログを確認
docker-compose logs langfuse-server
```

### エラー3: "Invalid API key"

```bash
# 原因: 
# - キーが間違っている
# - 異なるLangfuseインスタンスのキーを使用している

# 解決策: ダッシュボードで新しいキーを発行
open http://localhost:3000
# Settings → API Keys → Create new key
```

---

## 📝 キー管理のベストプラクティス

### 1. .envファイルは絶対にコミットしない

```bash
# .gitignoreに含まれているか確認
cat .gitignore | grep .env

# 出力例:
# .env
# .env.local
```

### 2. チーム開発の場合

```bash
# .env.exampleは共有、実際のキーはSlack等で個別共有

# 各開発者が自分の.envを作成
cp .env.example .env
# キーを個別に設定
```

### 3. 本番環境

```bash
# 環境変数として注入（Dockerコンテナ起動時）
docker run -e LANGFUSE_PUBLIC_KEY=pk-lf-... \
           -e LANGFUSE_SECRET_KEY=sk-lf-... \
           ai-agent-evaluator

# またはKubernetes Secrets等を使用
```

### 4. キーローテーション

定期的にキーを再発行：
```
Settings → API Keys → Revoke old key → Create new key
```

---

## 🎓 まとめ

| 状況 | キー取得方法 | LANGFUSE_HOST |
|------|------------|---------------|
| **新規ローカル** | ダッシュボードで新規作成 | `http://localhost:3000` |
| **既存セルフホスト共有** | 既存のキーを使用可能 | 同じインスタンスのURL |
| **Cloudを使用** | Cloud dashboardで作成 | `https://us.cloud.langfuse.com` |
| **完全に独立** | 新しいインスタンス+新規キー | 専用ポート |

**重要**: 
- ❌ 他のインスタンスのキーは流用できません
- ✅ 同じインスタンス内なら複数プロジェクトで共有可能
- ✅ セルフホストなら無料・無制限で使用可能

---

## 🚀 次のステップ

キーを取得したら：

```bash
# 1. 動作確認
python examples/simple_test.py

# 2. Langfuse統合テスト
python examples/run_with_langfuse.py

# 3. ダッシュボードで確認
open http://localhost:3000
```

トレースが表示されれば成功です！🎉
