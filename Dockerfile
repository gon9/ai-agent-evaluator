# Use Python 3.12 slim image
FROM python:3.12-slim

# Set environment variables
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    UV_SYSTEM_PYTHON=1

# Install uv
RUN pip install --no-cache-dir uv

# Set working directory
WORKDIR /app

# Copy project files
COPY pyproject.toml .
COPY .python-version .
COPY README.md .
COPY src/ ./src/

# Install dependencies using uv
RUN uv pip install -e .

# Create directory for evaluation results
RUN mkdir -p /app/evaluation_results

# Set the default command
CMD ["python", "-m", "src.main"]
