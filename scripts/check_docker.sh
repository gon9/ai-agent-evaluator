#!/bin/bash

# Docker環境チェックスクリプト

set -e

echo "🐳 Docker環境をチェックしています..."
echo ""

# カラー設定
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Docker Desktopのチェック
if pgrep -f "Docker Desktop" > /dev/null; then
    echo -e "${GREEN}✓ Docker Desktop は起動しています${NC}"
else
    echo -e "${RED}✗ Docker Desktop が起動していません${NC}"
    echo ""
    echo "Docker Desktopを起動してください:"
    echo "  1. Spotlight (Cmd+Space) で 'Docker' と入力"
    echo "  2. または: open -a Docker"
    echo ""
    exit 1
fi

# Dockerコマンドのチェック
if command -v docker &> /dev/null; then
    DOCKER_VERSION=$(docker --version)
    echo -e "${GREEN}✓ Docker: ${DOCKER_VERSION}${NC}"
else
    echo -e "${RED}✗ Dockerコマンドが見つかりません${NC}"
    echo "Docker Desktopをインストールしてください"
    exit 1
fi

# Docker Composeのチェック
if command -v docker-compose &> /dev/null; then
    COMPOSE_VERSION=$(docker-compose --version)
    echo -e "${GREEN}✓ Docker Compose: ${COMPOSE_VERSION}${NC}"
else
    echo -e "${RED}✗ Docker Composeが見つかりません${NC}"
    exit 1
fi

# Dockerデーモンの接続チェック
if docker info > /dev/null 2>&1; then
    echo -e "${GREEN}✓ Dockerデーモンに接続できます${NC}"
else
    echo -e "${YELLOW}⚠ Dockerデーモンに接続できません${NC}"
    echo "Docker Desktopが完全に起動するまで待ってください（1-2分）"
    echo ""
    echo "再度チェック中..."
    
    # リトライ（最大30秒）
    for i in {1..30}; do
        sleep 1
        if docker info > /dev/null 2>&1; then
            echo -e "${GREEN}✓ Dockerデーモンに接続できました${NC}"
            break
        fi
        echo -n "."
        
        if [ $i -eq 30 ]; then
            echo ""
            echo -e "${RED}✗ タイムアウト: Dockerデーモンに接続できません${NC}"
            exit 1
        fi
    done
    echo ""
fi

# イメージの確認
echo ""
echo "📦 Dockerイメージをチェック中..."
if docker image ls langfuse/langfuse:2 --format "{{.Repository}}" | grep -q "langfuse"; then
    echo -e "${GREEN}✓ langfuse/langfuse:2 イメージがあります${NC}"
else
    echo -e "${YELLOW}⚠ langfuse/langfuse:2 イメージがありません（初回起動時にダウンロードされます）${NC}"
fi

# コンテナの確認
echo ""
echo "🔍 Langfuse関連コンテナをチェック中..."
if docker ps -a --format "{{.Names}}" | grep -q "langfuse"; then
    echo -e "${GREEN}既存のLangfuseコンテナ:${NC}"
    docker ps -a --filter "name=langfuse" --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}"
else
    echo -e "${YELLOW}⚠ Langfuseコンテナはまだ作成されていません${NC}"
fi

echo ""
echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}✅ Docker環境は正常です！${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""
echo "次のステップ:"
echo "  docker-compose up -d langfuse-server postgres"
