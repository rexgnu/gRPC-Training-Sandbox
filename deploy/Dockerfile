FROM python:3.10-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    netcat-openbsd \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy proto files and generate code
COPY proto/ ./proto/
RUN mkdir -p ./generated/proto && \
    python -m grpc_tools.protoc \
        --proto_path=./proto \
        --python_out=./generated/proto \
        --grpc_python_out=./generated/proto \
        ./proto/*.proto && \
    touch generated/__init__.py generated/proto/__init__.py && \
    # Fix imports in generated _grpc.py files to use proper module paths
    python -c "import os, re, glob; [open(f, 'r+').write(re.sub(r'^import ([a-z_]+)_pb2 as ([a-z_]+)__pb2', r'from generated.proto import \1_pb2 as \2__pb2', open(f).read(), flags=re.MULTILINE)) or open(f, 'r+').seek(0) or open(f, 'r+').write(re.sub(r'^from ([a-z_]+)_pb2 import', r'from generated.proto.\1_pb2 import', open(f).read(), flags=re.MULTILINE)) for f in glob.glob('generated/proto/*_pb2_grpc.py')]"

# Set PYTHONPATH to include the app directory
ENV PYTHONPATH=/app

# Copy application code
COPY services/ ./services/
COPY clients/ ./clients/

# Default command (can be overridden in docker-compose)
CMD ["python", "-m", "services.user_service.server"]
