# gRPC Training Sandbox

A comprehensive, hands-on gRPC training environment that teaches gRPC from beginner to advanced through guided exercises.

## 🎯 Overview

This sandbox provides a complete learning environment for gRPC using a realistic payments domain. You'll learn by doing, not just reading, with progressive lessons that build on each other.

### What You'll Learn

- **Basics**: Unary RPC, Protocol Buffers, code generation
- **Reliability**: Deadlines, error handling, metadata
- **Advanced Features**: Streaming (server, client, bidirectional)
- **Production Patterns**: Interceptors, reflection, retries, idempotency
- **Operations**: Observability, security (TLS/mTLS), performance

### Architecture

The sandbox includes four gRPC services:

- **UserService** (port 50051): User management
- **WalletService** (port 50052): Wallet operations (credit, debit, balance)
- **FxService** (port 50053): Foreign exchange quotes
- **PaymentService** (port 50054): Payment processing

All services run in Docker containers and use in-memory storage for simplicity.

## 🚀 Quick Start

### Prerequisites

- Python 3.10+
- Docker & Docker Compose
- [uv](https://github.com/astral-sh/uv) (recommended) or pip/venv
- Make (optional, but recommended)
- OpenSSL (for TLS certificate generation in Lesson 11)

### Setup

1. **Clone and navigate to the project:**
   ```bash
   cd grpc
   ```

2. **Install dependencies:**
   
   **With uv (recommended - faster):**
   ```bash
   # Install uv if you don't have it
   curl -LsSf https://astral.sh/uv/install.sh | sh
   
   # Sync dependencies (creates .venv automatically)
   make sync
   ```
   
   **Or manually with uv:**
   ```bash
   uv sync
   ```
   
   **With traditional venv:**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

3. **Generate Python code from Protocol Buffers:**
   ```bash
   make gen
   ```

4. **Start all services:**
   ```bash
   make up
   ```

4. **Verify services are running:**
   ```bash
   docker-compose -f deploy/docker-compose.yml ps
   ```

5. **Start with Lesson 1:**
   ```bash
   # Read the lesson guide
   cat lessons/lesson-01-hello-grpc.md
   
   # Run the lesson validation
   make lesson-1
   ```

## 📚 Lessons

| Lesson | Topic | Description |
|--------|-------|-------------|
| [Lesson 1](lessons/lesson-01-hello-grpc.md) | Hello gRPC | Unary RPC, server + client, codegen |
| [Lesson 2](lessons/lesson-02-protos-api-design.md) | Protos & API Design | Package naming, versioning, backward compatibility |
| [Lesson 3](lessons/lesson-03-deadlines-cancellation.md) | Deadlines & Cancellation | Client deadlines, server context cancellation |
| [Lesson 4](lessons/lesson-04-error-handling.md) | Error Handling | gRPC status codes, rich error details |
| [Lesson 5](lessons/lesson-05-metadata.md) | Metadata | Request IDs, auth tokens |
| [Lesson 6](lessons/lesson-06-streaming.md) | Streaming | Server, client, and bidirectional streaming |
| [Lesson 7](lessons/lesson-07-interceptors.md) | Interceptors | Logging, auth, and metrics interceptors |
| [Lesson 8](lessons/lesson-08-reflection-tooling.md) | Reflection & Tooling | Server reflection, grpcurl |
| [Lesson 9](lessons/lesson-09-retries-idempotency.md) | Retries & Idempotency | Client retries, idempotency keys |
| [Lesson 10](lessons/lesson-10-observability.md) | Observability | Structured logging, Prometheus metrics, tracing |
| [Lesson 11](lessons/lesson-11-security.md) | Security | TLS, mTLS, secure connections |
| [Lesson 12](lessons/lesson-12-performance.md) | Performance | Connection reuse, concurrency, compression |

## 🛠️ Available Commands

```bash
make help          # Show all available commands
make up            # Start all services
make down          # Stop all services
make gen           # Generate Python code from protos
make test          # Run all tests
make lint          # Run code linters
make clean         # Clean generated files and containers
make lesson-N      # Run lesson N validation (e.g., make lesson-1)
```

## 📁 Project Structure

```
grpc/
├── proto/              # Protocol Buffer definitions
├── services/           # gRPC service implementations
├── clients/            # Client implementations
├── lessons/            # Lesson guides (markdown)
├── scripts/            # Utility scripts
├── deploy/             # Docker configuration
├── tests/              # Test files
└── generated/          # Generated Python code (gitignored)
```

## 🧪 Running Tests

Run all tests:
```bash
make test
```

Run a specific lesson test:
```bash
pytest tests/test_lesson_01.py -v
```

## 📝 Development

### Generating Code from Protos

After modifying `.proto` files:
```bash
make gen
```

### Running Services Locally (without Docker)

```bash
# Terminal 1: UserService
python -m services.user_service.server

# Terminal 2: WalletService
python -m services.wallet_service.server

# Terminal 3: FxService
python -m services.fx_service.server

# Terminal 4: PaymentService
python -m services.payment_service.server
```

### Code Quality

```bash
make lint  # Runs black, mypy, pylint
```

## 🐛 Troubleshooting

### Services won't start

1. **Docker daemon not running:**
   ```bash
   # Start Docker Desktop (macOS/Windows) or Docker service (Linux)
   # macOS: Open Docker Desktop application
   # Linux: sudo systemctl start docker
   ```

2. Check if ports 50051-50054 are available:
   ```bash
   lsof -i :50051
   ```

3. Check Docker logs:
   ```bash
   docker-compose -f deploy/docker-compose.yml logs
   ```

### Proto generation fails

1. Ensure `grpcio-tools` is installed:
   ```bash
   pip install -r requirements.txt
   ```

2. Check proto file syntax:
   ```bash
   protoc --proto_path=proto proto/*.proto --dry-run
   ```

### Import errors

1. Ensure generated code exists:
   ```bash
   make gen
   ```

2. Check Python path includes project root

## 📖 Learning Path

1. Start with **Lesson 1** - get familiar with basic gRPC concepts
2. Progress through lessons sequentially - each builds on the previous
3. Complete exercises in each lesson guide
4. Validate your work with `make lesson-N`
5. Experiment! Modify code and see what happens

## 🤝 Contributing

This is a training sandbox. Feel free to:
- Add more exercises
- Improve lesson guides
- Fix bugs
- Add new lessons

## 📄 License

This project is for educational purposes.

## 🙏 Acknowledgments

Built with:
- [gRPC](https://grpc.io/)
- [Protocol Buffers](https://protobuf.dev/)
- [Python](https://www.python.org/)
- [Docker](https://www.docker.com/)

---

**Happy Learning! 🚀**
