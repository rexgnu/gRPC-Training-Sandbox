.PHONY: help up down gen test lint clean install sync lesson-1 lesson-2 lesson-3 lesson-4 lesson-5 lesson-6 lesson-7 lesson-8 lesson-9 lesson-10 lesson-11 lesson-12

# Detect if uv is available
UV := $(shell command -v uv 2> /dev/null)

help:
	@echo "gRPC Training Sandbox - Available Commands:"
	@echo "  make sync        - Install Python dependencies (using uv or pip)"
	@echo "  make up          - Start all services via Docker Compose"
	@echo "  make down        - Stop all services"
	@echo "  make gen         - Generate Python code from proto files"
	@echo "  make test        - Run all lesson tests"
	@echo "  make lint        - Run code linters"
	@echo "  make clean       - Remove generated code and containers"
	@echo "  make lesson-N    - Run lesson N client and validation"

sync:
	@if [ -n "$(UV)" ]; then \
		echo "Using uv to sync dependencies..."; \
		uv sync; \
	else \
		echo "uv not found. Installing dependencies with pip..."; \
		if [ ! -d ".venv" ]; then \
			python3 -m venv .venv; \
		fi; \
		.venv/bin/pip install -r requirements.txt; \
	fi

up:
	@echo "Starting all gRPC services..."
	docker-compose -f deploy/docker-compose.yml up -d
	@echo "Waiting for services to be ready..."
	@bash scripts/wait_for_services.sh || true

down:
	@echo "Stopping all services..."
	docker-compose -f deploy/docker-compose.yml down

gen:
	@echo "Generating Python code from proto files..."
	@if [ -n "$(UV)" ]; then \
		PYTHONWARNINGS=ignore::UserWarning uv run python -m grpc_tools.protoc --proto_path=./proto --python_out=./generated/proto --grpc_python_out=./generated/proto ./proto/*.proto && \
		touch generated/__init__.py generated/proto/__init__.py; \
	elif [ -d ".venv" ]; then \
		PYTHONWARNINGS=ignore::UserWarning .venv/bin/python -m grpc_tools.protoc --proto_path=./proto --python_out=./generated/proto --grpc_python_out=./generated/proto ./proto/*.proto && \
		touch generated/__init__.py generated/proto/__init__.py; \
	else \
		bash scripts/gen_proto.sh; \
	fi

test:
	@echo "Running all tests..."
	@if [ -n "$(UV)" ]; then \
		uv run pytest tests/ -v; \
	elif [ -d ".venv" ]; then \
		.venv/bin/pytest tests/ -v; \
	else \
		pytest tests/ -v; \
	fi

lint:
	@echo "Running linters..."
	@if [ -n "$(UV)" ]; then \
		uv run black --check .; \
		uv run mypy . --ignore-missing-imports || true; \
		uv run pylint services/ clients/ --disable=all --enable=E,F || true; \
	elif [ -d ".venv" ]; then \
		.venv/bin/black --check .; \
		.venv/bin/mypy . --ignore-missing-imports || true; \
		.venv/bin/pylint services/ clients/ --disable=all --enable=E,F || true; \
	else \
		black --check .; \
		mypy . --ignore-missing-imports || true; \
		pylint services/ clients/ --disable=all --enable=E,F || true; \
	fi

clean:
	@echo "Cleaning up..."
	rm -rf generated/ .venv/
	docker-compose -f deploy/docker-compose.yml down -v
	find . -type d -name __pycache__ -exec rm -r {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete 2>/dev/null || true

lesson-1:
	@echo "Running Lesson 1..."
	@if [ -n "$(UV)" ]; then uv run pytest tests/test_lesson_01.py -v; \
	elif [ -d ".venv" ]; then .venv/bin/pytest tests/test_lesson_01.py -v; \
	else python -m pytest tests/test_lesson_01.py -v; fi

lesson-2:
	@echo "Running Lesson 2..."
	@if [ -n "$(UV)" ]; then uv run pytest tests/test_lesson_02.py -v; \
	elif [ -d ".venv" ]; then .venv/bin/pytest tests/test_lesson_02.py -v; \
	else python -m pytest tests/test_lesson_02.py -v; fi

lesson-3:
	@echo "Running Lesson 3..."
	@if [ -n "$(UV)" ]; then uv run pytest tests/test_lesson_03.py -v; \
	elif [ -d ".venv" ]; then .venv/bin/pytest tests/test_lesson_03.py -v; \
	else python -m pytest tests/test_lesson_03.py -v; fi

lesson-4:
	@echo "Running Lesson 4..."
	@if [ -n "$(UV)" ]; then uv run pytest tests/test_lesson_04.py -v; \
	elif [ -d ".venv" ]; then .venv/bin/pytest tests/test_lesson_04.py -v; \
	else python -m pytest tests/test_lesson_04.py -v; fi

lesson-5:
	@echo "Running Lesson 5..."
	@if [ -n "$(UV)" ]; then uv run pytest tests/test_lesson_05.py -v; \
	elif [ -d ".venv" ]; then .venv/bin/pytest tests/test_lesson_05.py -v; \
	else python -m pytest tests/test_lesson_05.py -v; fi

lesson-6:
	@echo "Running Lesson 6..."
	@if [ -n "$(UV)" ]; then uv run pytest tests/test_lesson_06.py -v; \
	elif [ -d ".venv" ]; then .venv/bin/pytest tests/test_lesson_06.py -v; \
	else python -m pytest tests/test_lesson_06.py -v; fi

lesson-7:
	@echo "Running Lesson 7..."
	@if [ -n "$(UV)" ]; then uv run pytest tests/test_lesson_07.py -v; \
	elif [ -d ".venv" ]; then .venv/bin/pytest tests/test_lesson_07.py -v; \
	else python -m pytest tests/test_lesson_07.py -v; fi

lesson-8:
	@echo "Running Lesson 8..."
	@if [ -n "$(UV)" ]; then uv run pytest tests/test_lesson_08.py -v; \
	elif [ -d ".venv" ]; then .venv/bin/pytest tests/test_lesson_08.py -v; \
	else python -m pytest tests/test_lesson_08.py -v; fi

lesson-9:
	@echo "Running Lesson 9..."
	@if [ -n "$(UV)" ]; then uv run pytest tests/test_lesson_09.py -v; \
	elif [ -d ".venv" ]; then .venv/bin/pytest tests/test_lesson_09.py -v; \
	else python -m pytest tests/test_lesson_09.py -v; fi

lesson-10:
	@echo "Running Lesson 10..."
	@if [ -n "$(UV)" ]; then uv run pytest tests/test_lesson_10.py -v; \
	elif [ -d ".venv" ]; then .venv/bin/pytest tests/test_lesson_10.py -v; \
	else python -m pytest tests/test_lesson_10.py -v; fi

lesson-11:
	@echo "Running Lesson 11..."
	@if [ -n "$(UV)" ]; then uv run pytest tests/test_lesson_11.py -v; \
	elif [ -d ".venv" ]; then .venv/bin/pytest tests/test_lesson_11.py -v; \
	else python -m pytest tests/test_lesson_11.py -v; fi

lesson-12:
	@echo "Running Lesson 12..."
	@if [ -n "$(UV)" ]; then uv run pytest tests/test_lesson_12.py -v; \
	elif [ -d ".venv" ]; then .venv/bin/pytest tests/test_lesson_12.py -v; \
	else python -m pytest tests/test_lesson_12.py -v; fi
