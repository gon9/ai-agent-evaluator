#!/bin/bash

# Langfuse セットアップスクリプト

set -e

echo "🚀 Langfuse セットアップを開始します..."

# カラー設定
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# .envファイルの確認
if [ ! -f .env ]; then
    echo -e "${YELLOW}⚠ .envファイルが見つかりません。作成します...${NC}"
    cp .env.example .env
    echo -e "${GREEN}✓ .envファイルを作成しました${NC}"
fi

# Langfuse認証キーの生成
if ! grep -q "LANGFUSE_PUBLIC_KEY=pk-lf-" .env 2>/dev/null; then
    echo -e "${YELLOW}Langfuse認証キーを生成していますか? (y/n)${NC}"
    read -r response
    if [[ "$response" =~ ^[Yy]$ ]]; then
        # ランダムなキーを生成
        PUBLIC_KEY="pk-lf-$(openssl rand -hex 16)"
        SECRET_KEY="sk-lf-$(openssl rand -hex 32)"
        
        # .envに追加
        sed -i.bak "s|LANGFUSE_PUBLIC_KEY=.*|LANGFUSE_PUBLIC_KEY=$PUBLIC_KEY|g" .env
        sed -i.bak "s|LANGFUSE_SECRET_KEY=.*|LANGFUSE_SECRET_KEY=$SECRET_KEY|g" .env
        
        echo -e "${GREEN}✓ Langfuse認証キーを生成しました${NC}"
        echo -e "  Public Key: ${PUBLIC_KEY}"
        echo -e "  Secret Key: ${SECRET_KEY:0:20}..."
    fi
fi

# NEXTAUTHシークレットの生成
if ! grep -q "NEXTAUTH_SECRET=" .env 2>/dev/null; then
    NEXTAUTH_SECRET=$(openssl rand -hex 32)
    echo "NEXTAUTH_SECRET=$NEXTAUTH_SECRET" >> .env
    echo -e "${GREEN}✓ NEXTAUTH_SECRETを生成しました${NC}"
fi

# Dockerの確認
if ! command -v docker &> /dev/null; then
    echo -e "${RED}✗ Dockerがインストールされていません${NC}"
    exit 1
fi

if ! command -v docker-compose &> /dev/null; then
    echo -e "${RED}✗ Docker Composeがインストールされていません${NC}"
    exit 1
fi

echo -e "${GREEN}✓ Docker環境を確認しました${NC}"

# Langfuseサーバーの起動
echo -e "${YELLOW}Langfuseサーバーを起動しますか? (y/n)${NC}"
read -r response
if [[ "$response" =~ ^[Yy]$ ]]; then
    echo "Langfuseサーバーを起動中..."
    docker-compose -f docker-compose.langfuse.yml up -d langfuse-server postgres
    
    echo -e "${YELLOW}サーバーの起動を待っています（最大60秒）...${NC}"
    
    # ヘルスチェック
    for i in {1..60}; do
        if curl -s http://localhost:3000/api/public/health > /dev/null 2>&1; then
            echo -e "${GREEN}✓ Langfuseサーバーが起動しました${NC}"
            break
        fi
        sleep 1
        echo -n "."
    done
    echo ""
    
    echo -e "${GREEN}========================================${NC}"
    echo -e "${GREEN}Langfuseセットアップが完了しました！${NC}"
    echo -e "${GREEN}========================================${NC}"
    echo ""
    echo "次のステップ:"
    echo "1. Langfuse Dashboardにアクセス:"
    echo "   ${YELLOW}http://localhost:3000${NC}"
    echo ""
    echo "2. 初回ログイン:"
    echo "   - アカウントを作成してください"
    echo "   - プロジェクトを作成してください"
    echo ""
    echo "3. APIキーを取得:"
    echo "   - Settings → API Keys"
    echo "   - 生成されたキーを.envファイルに設定"
    echo ""
    echo "4. 評価を実行:"
    echo "   ${YELLOW}docker-compose -f docker-compose.langfuse.yml up evaluator${NC}"
    echo ""
    echo "5. または直接実行:"
    echo "   ${YELLOW}python examples/run_evaluation.py${NC}"
else
    echo -e "${YELLOW}手動でセットアップする場合:${NC}"
    echo "  docker-compose -f docker-compose.langfuse.yml up -d"
fi

echo ""
echo "詳細はドキュメントを参照: docs/MIGRATION_TO_LANGFUSE.md"
