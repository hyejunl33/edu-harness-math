FROM python:3.11-slim

WORKDIR /app

COPY pyproject.toml requirements.txt README.md ./
COPY src ./src
COPY data ./data

RUN pip install --no-cache-dir --no-build-isolation -r requirements.txt && \
    pip install --no-cache-dir --no-deps --no-build-isolation -e .

EXPOSE 7860

CMD ["uvicorn", "edu_harness.web.app:app", "--host", "0.0.0.0", "--port", "7860"]
