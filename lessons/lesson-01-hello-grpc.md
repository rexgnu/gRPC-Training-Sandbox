# Lesson 1: Hello gRPC

## Objective

Learn the fundamentals of gRPC by creating your first unary RPC call. You'll understand how Protocol Buffers work, how code generation happens, and how to implement a simple server and client.

## Concepts

### What is gRPC?

gRPC is a high-performance RPC (Remote Procedure Call) framework that uses Protocol Buffers for serialization. Unlike REST APIs, gRPC:

- Uses HTTP/2 for transport (multiplexing, header compression)
- Uses Protocol Buffers (protobuf) for efficient binary serialization
- Supports streaming (server, client, bidirectional)
- Has built-in support for deadlines, cancellation, and error handling

### Unary RPC

Unary RPC is the simplest form: one request → one response. It's similar to a function call:

```
Client                    Server
  |                         |
  |--- CreateUser() ------->|
  |                         | (process)
  |<-- User Response -------|
  |                         |
```

### Protocol Buffers

Protocol Buffers (protobuf) are language-neutral, platform-neutral serialization format. You define your API in `.proto` files, then generate code for your language.

**Key benefits:**
- Compact binary format (smaller than JSON)
- Strong typing
- Backward/forward compatibility
- Code generation for multiple languages

## Tasks

### Task 1: Examine the Proto Definition

Look at `proto/user.proto`:

```protobuf
service UserService {
  rpc CreateUser(CreateUserRequest) returns (CreateUserResponse);
  rpc GetUser(GetUserRequest) returns (GetUserResponse);
}
```

This defines:
- A service called `UserService`
- Two RPC methods: `CreateUser` and `GetUser`
- Request/response message types

### Task 2: Generate Python Code

Generate Python code from the proto files:

```bash
make gen
```

**What happened?**
- `grpc_tools.protoc` read your `.proto` files
- Generated Python classes in `generated/proto/`
- Created gRPC stubs for client and server

**Check the output:**
```bash
ls -la generated/proto/
```

You should see files like:
- `user_pb2.py` - Message classes
- `user_pb2_grpc.py` - Service stubs

### Task 3: Start the Services

Start all services using Docker Compose:

```bash
make up
```

Verify services are running:
```bash
docker-compose -f deploy/docker-compose.yml ps
```

### Task 4: Create Your First Client

Create a simple Python script to call the UserService:

```python
from clients.lesson_clients import Lesson1Client

client = Lesson1Client(host="localhost", port=50051)

# Create a user
user = client.create_user(email="alice@example.com", name="Alice")
print(f"Created user: {user.user_id}")
print(f"Email: {user.email}")

# Get the user
retrieved = client.get_user(user.user_id)
print(f"Retrieved user: {retrieved.name}")

client.close()
```

Save this as `examples/lesson1_client.py` and run:

```bash
python examples/lesson1_client.py
```

### Task 5: Understand the Flow

Trace through what happens:

1. **Client side:**
   - Creates a channel to `localhost:50051`
   - Creates a stub (client) for `UserService`
   - Calls `CreateUser` with a request message
   - Receives a response message

2. **Server side:**
   - Listens on port 50051
   - Receives the `CreateUser` request
   - Processes it (creates user in memory)
   - Returns `CreateUserResponse` with the user

## Expected Output

When you run the client, you should see:

```
Created user: 550e8400-e29b-41d4-a716-446655440000
Email: alice@example.com
Retrieved user: Alice
```

## Validation

Run the lesson validation:

```bash
make lesson-1
```

Or directly:
```bash
pytest tests/test_lesson_01.py -v
```

## Common Pitfalls

1. **Import errors**: Make sure you ran `make gen` first
2. **Connection refused**: Ensure services are running (`make up`)
3. **Port conflicts**: Check if ports 50051-50054 are already in use
4. **Proto syntax errors**: Validate your `.proto` files before generating

## Key Takeaways

- gRPC uses Protocol Buffers for API definition
- Code generation creates client/server stubs
- Unary RPC = one request, one response
- Channels connect clients to servers
- Stubs provide type-safe RPC methods

## Next Steps

Proceed to [Lesson 2: Protos & API Design](lesson-02-protos-api-design.md) to learn about proto best practices and backward compatibility.
