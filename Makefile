.PHONY: help install test format lint clean docker-build docker-run docker-stop langfuse-setup langfuse-start langfuse-stop

help:
	@echo "Available commands:"
	@echo "  make install          - Install dependencies with uv"
	@echo "  make test             - Run tests"
	@echo "  make format           - Format code with black"
	@echo "  make lint             - Run linter checks"
	@echo "  make type-check       - Run type checking with mypy"
	@echo "  make clean            - Clean up temporary files"
	@echo "  make docker-build     - Build Docker image"
	@echo "  make docker-run       - Run evaluation in Docker"
	@echo "  make docker-stop      - Stop Docker containers"
	@echo "  make run-example      - Run example evaluation"
	@echo ""
	@echo "Langfuse commands:"
	@echo "  make langfuse-setup   - Setup Langfuse (first time)"
	@echo "  make langfuse-start   - Start Langfuse server"
	@echo "  make langfuse-stop    - Stop Langfuse server"
	@echo "  make langfuse-run     - Run evaluation with Langfuse"
	@echo "  make langfuse-logs    - Show Langfuse logs"
	@echo "  make langfuse-clean   - Clean Langfuse data"

install:  ## 依存関係をインストール (uv使用)
	uv pip install -e .

install-dev:  ## 開発用依存関係を含めてインストール
	uv pip install -e ".[dev]"

test:  ## テストを実行
	pytest tests/ -v

format:  ## コードをフォーマット
	black src/ examples/ tests/
	ruff check --fix src/ examples/ tests/

lint:  ## リンターを実行
	ruff check src/ examples/ tests/
	mypy src/

clean:  ## 一時ファイルとキャッシュを削除
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type d -name "*.egg-info" -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	rm -rf .pytest_cache
	rm -rf .mypy_cache
	rm -rf .ruff_cache
	rm -rf dist/
	rm -rf build/

docker-build:  ## Dockerイメージをビルド
	docker-compose build

docker-run:  ## Docker環境で評価を実行
	docker-compose up evaluator

docker-stop:
	docker-compose down

docker-notebook:  ## Jupyter Notebookを起動
	docker-compose up notebook

docker-clean:  ## Dockerリソースをクリーンアップ
	docker-compose down -v
	docker system prune -f

# Langfuse commands
langfuse-setup:
	@echo "Setting up Langfuse..."
	./scripts/setup_langfuse.sh

langfuse-start:
	@echo "Starting Langfuse server..."
	docker-compose up -d langfuse-server postgres
	@echo "Langfuse dashboard: http://localhost:3000"

langfuse-stop:
	@echo "Stopping Langfuse server..."
	docker-compose down

langfuse-run:
	@echo "Running evaluation with Langfuse..."
	python examples/run_with_langfuse.py

langfuse-run-docker:
	@echo "Running evaluation with Langfuse (Docker)..."
	docker-compose up evaluator

langfuse-logs:
	@echo "Showing Langfuse logs..."
	docker-compose logs -f langfuse-server

langfuse-clean:
	@echo "Cleaning Langfuse data..."
	docker-compose down -v
	@echo "⚠️  All Langfuse data has been deleted"

langfuse-dashboard:
	@echo "Opening Langfuse dashboard..."
	@open http://localhost:3000 2>/dev/null || xdg-open http://localhost:3000 2>/dev/null || echo "Please open http://localhost:3000 in your browser"

run-example:  ## サンプル評価を実行
	python examples/run_evaluation.py

env-setup:  ## 環境ファイルをセットアップ
	cp .env.example .env
	@echo "Please edit .env file and add your API keys"

quick-start: env-setup install run-example  ## クイックスタート（環境設定 -> インストール -> 実行）
