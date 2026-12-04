FROM python:3.11-slim

WORKDIR /app

# Install Chromium + Korean fonts so /api/lesson-plan/pdf works inside HF Spaces Docker
RUN apt-get update && apt-get install -y --no-install-recommends \
    chromium fonts-nanum fonts-noto-cjk && \
    rm -rf /var/lib/apt/lists/*

COPY pyproject.toml requirements.txt README.md ./
COPY src ./src
COPY data ./data

RUN pip install --no-cache-dir --no-build-isolation -r requirements.txt && \
    pip install --no-cache-dir --no-deps --no-build-isolation -e .

EXPOSE 7860

CMD ["uvicorn", "edu_harness.web.app:app", "--host", "0.0.0.0", "--port", "7860"]
