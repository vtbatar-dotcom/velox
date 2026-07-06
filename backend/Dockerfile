FROM python:3.11-slim
RUN apt-get update && apt-get install -y --no-install-recommends build-essential cmake && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY requirements.txt .
ARG ARM_BUILD=""
RUN if [ -n "$ARM_BUILD" ]; then \
      CMAKE_ARGS="-DLLAMA_KLEIDIAI=ON" pip install --no-cache-dir llama-cpp-python; \
    else \
      pip install --no-cache-dir llama-cpp-python --extra-index-url https://abetlen.github.io/llama-cpp-python/whl/cpu --prefer-binary; \
    fi && \
    pip install --no-cache-dir -r requirements.txt
COPY velox/ velox/
EXPOSE 8000
CMD ["uvicorn", "velox.app:app", "--host", "0.0.0.0", "--port", "8000"]
