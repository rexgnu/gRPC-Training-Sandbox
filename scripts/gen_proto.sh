#!/bin/bash
# Generate Python code from Protocol Buffer definitions

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
PROTO_DIR="$PROJECT_ROOT/proto"
OUTPUT_DIR="$PROJECT_ROOT/generated"

echo "Generating Python code from proto files..."

# Create output directory
mkdir -p "$OUTPUT_DIR/proto"

# Check for uv first (preferred)
if command -v uv &> /dev/null; then
    PYTHON_CMD="uv run python"
# Check if we're in a uv project (.venv)
elif [ -d "../.venv" ]; then
    PYTHON_CMD="../.venv/bin/python"
elif [ -d ".venv" ]; then
    PYTHON_CMD=".venv/bin/python"
# Check for traditional venv
elif [ -d "../venv" ]; then
    PYTHON_CMD="../venv/bin/python"
elif [ -d "venv" ]; then
    PYTHON_CMD="venv/bin/python"
# Detect Python command (python3 or python)
elif command -v python3 &> /dev/null; then
    PYTHON_CMD=python3
elif command -v python &> /dev/null; then
    PYTHON_CMD=python
else
    echo "Error: python3 or python not found"
    echo "Please install uv: curl -LsSf https://astral.sh/uv/install.sh | sh"
    echo "Or create a virtual environment: python3 -m venv .venv"
    exit 1
fi

# Check if grpc_tools is installed
if ! $PYTHON_CMD -m grpc_tools.protoc --version &> /dev/null 2>&1; then
    echo "Error: grpc_tools not found. Please install dependencies first:"
    echo ""
    echo "With uv (recommended):"
    echo "  make sync"
    echo ""
    echo "Or manually with uv:"
    echo "  uv sync"
    echo ""
    echo "Or with traditional venv:"
    echo "  python3 -m venv .venv"
    echo "  source .venv/bin/activate"
    echo "  pip install -r requirements.txt"
    exit 1
fi

# Generate Python code (suppress deprecation warning from grpc_tools)
PYTHONWARNINGS=ignore::UserWarning $PYTHON_CMD -m grpc_tools.protoc \
    --proto_path="$PROTO_DIR" \
    --python_out="$OUTPUT_DIR/proto" \
    --grpc_python_out="$OUTPUT_DIR/proto" \
    "$PROTO_DIR"/*.proto

# Create __init__.py files
touch "$OUTPUT_DIR/__init__.py"
touch "$OUTPUT_DIR/proto/__init__.py"

echo "Proto code generation complete!"
echo "Generated files are in: $OUTPUT_DIR/proto/"
