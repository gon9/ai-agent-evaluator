# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.2.0] - 2025-10-02

### Added
- Langfuse integration as default backend
- Automatic tracing for all evaluations
- Real-time dashboard support
- LLM-as-a-Judge evaluation support
- Docker Compose configuration with Langfuse server
- Setup script for Langfuse (`scripts/setup_langfuse.sh`)
- Langfuse-native agent example (`examples/langfuse_agent.py`)
- Simple test script (`examples/simple_test.py`) for quick verification
- Comprehensive Langfuse documentation
- Makefile commands for Langfuse operations
- GitHub Actions CI/CD workflow
- CHANGELOG.md for version tracking

### Changed
- **BREAKING**: `docker-compose.yml` now includes Langfuse by default
- Langfuse is now the default backend (can be disabled with `use_langfuse=False`)
- Updated README with Langfuse quickstart
- Enhanced evaluator to automatically record traces
- Updated dependencies to include Langfuse 3.6.0 and OpenTelemetry
- Renamed old `docker-compose.yml` to `docker-compose.simple.yml`

### Fixed
- Fixed test imports (added `TaskResult` to test_evaluator.py)
- Fixed Langfuse import for compatibility with version 3.6.0
- Fixed pyproject.toml build configuration for hatchling

### Documentation
- Added `docs/LANGFUSE_INTEGRATION.md` - Integration overview
- Added `docs/MIGRATION_TO_LANGFUSE.md` - Detailed migration plan
- Added `docs/LANGFUSE_QUICKSTART.md` - Quickstart guide

## [0.1.0] - 2025-10-02

### Added
- Initial release of AI Agent Evaluator
- Core evaluation framework with AgentEvaluator class
- Data models with Pydantic
- Planning Benchmark (5 tasks)
- Tool Use Benchmark (6 tasks)
- Reflection Benchmark (6 tasks)
- Report generation in JSON, CSV, Markdown, and HTML formats
- Docker support
- Sample agent implementation (OpenAI GPT)
- Comprehensive documentation
- Unit tests
- Makefile for common tasks

### Features
- Multi-dimensional evaluation (Planning, Tool Use, Reflection, Reasoning, Memory, Multi-turn)
- Detailed metrics (success rate, cost efficiency, latency)
- Extensible architecture
- uv-based dependency management

### Documentation
- README.md with quickstart guide
- docs/QUICKSTART.md - 5-minute setup guide
- docs/CUSTOM_AGENT.md - Custom agent creation guide
- docs/BENCHMARKS.md - Benchmark details
- docs/METHODOLOGY.md - Evaluation methodology
- CONTRIBUTING.md - Contribution guidelines

[Unreleased]: https://github.com/yourusername/ai-agent-evaluator/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/yourusername/ai-agent-evaluator/releases/tag/v0.1.0
