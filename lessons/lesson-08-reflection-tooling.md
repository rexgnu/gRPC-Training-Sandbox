# Lesson 8: Reflection & Tooling

## Objective

Learn how to enable gRPC server reflection and use tools like `grpcurl` to interact with services without writing client code.

## Concepts

### What is Server Reflection?

Server reflection allows clients to discover service definitions at runtime. Without reflection, clients need pre-generated code. With reflection, tools can:

- List all services
- Describe service methods
- Call methods dynamically

### Why Use Reflection?

**Benefits:**
- **Debugging**: Quick testing without writing code
- **Exploration**: Discover API structure
- **Tooling**: Enable `grpcurl`, Postman, etc.
- **Documentation**: Self-describing APIs

**Trade-offs:**
- Slight performance overhead
- Security consideration (exposes API structure)
- Not needed in production (use generated code)

### grpcurl

`grpcurl` is like `curl` for gRPC. It uses reflection to call services:

```bash
# List services
grpcurl -plaintext localhost:50051 list

# Describe a service
grpcurl -plaintext localhost:50051 describe payments.v1.UserService

# Call a method
grpcurl -plaintext -d '{"email":"alice@example.com","name":"Alice"}' \
  localhost:50051 payments.v1.UserService/CreateUser
```

## Tasks

### Task 1: Enable Server Reflection

Modify server to enable reflection:

```python
from grpc_reflection.v1alpha import reflection

def serve(port: int = 50051):
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    user_pb2_grpc.add_UserServiceServicer_to_server(
        UserServiceServicer(), server
    )
    
    # Enable reflection
    SERVICE_NAMES = (
        user_pb2.DESCRIPTOR.services_by_name['UserService'].full_name,
        reflection.SERVICE_NAME,
    )
    reflection.enable_server_reflection(SERVICE_NAMES, server)
    
    server.add_insecure_port(f"[::]:{port}")
    server.start()
    return server
```

### Task 2: Install grpcurl

Install `grpcurl`:

```bash
# macOS
brew install grpcurl

# Linux
wget https://github.com/fullstorydev/grpcurl/releases/download/v1.8.7/grpcurl_1.8.7_linux_x86_64.tar.gz
tar -xzf grpcurl_1.8.7_linux_x86_64.tar.gz
sudo mv grpcurl /usr/local/bin/

# Or use Docker
docker run --rm -it --network host fullstorydev/grpcurl list localhost:50051
```

### Task 3: List Services

List all services:

```bash
grpcurl -plaintext localhost:50051 list
```

Expected output:
```
grpc.reflection.v1alpha.ServerReflection
payments.v1.UserService
```

### Task 4: Describe a Service

Get service details:

```bash
grpcurl -plaintext localhost:50051 describe payments.v1.UserService
```

Expected output:
```
payments.v1.UserService is a service:
service UserService {
  rpc CreateUser ( .payments.v1.CreateUserRequest ) returns ( .payments.v1.CreateUserResponse );
  rpc GetUser ( .payments.v1.GetUserRequest ) returns ( .payments.v1.GetUserResponse );
}
```

### Task 5: Call Methods

Call `CreateUser`:

```bash
grpcurl -plaintext \
  -d '{"email":"alice@example.com","name":"Alice"}' \
  localhost:50051 \
  payments.v1.UserService/CreateUser
```

Call `GetUser`:

```bash
grpcurl -plaintext \
  -d '{"user_id":"550e8400-e29b-41d4-a716-446655440000"}' \
  localhost:50051 \
  payments.v1.UserService/GetUser
```

### Task 6: Stream Methods

For server streaming:

```bash
grpcurl -plaintext \
  -d '{"payment_id":"payment-123"}' \
  localhost:50054 \
  payments.v1.PaymentService/StreamPaymentStatus
```

### Task 7: Use Metadata

Add metadata (request ID):

```bash
grpcurl -plaintext \
  -H "request-id: abc-123" \
  -d '{"email":"bob@example.com","name":"Bob"}' \
  localhost:50051 \
  payments.v1.UserService/CreateUser
```

### Task 8: Explore All Services

Explore each service:

```bash
# UserService
grpcurl -plaintext localhost:50051 list payments.v1.UserService

# WalletService
grpcurl -plaintext localhost:50052 list payments.v1.WalletService

# FxService
grpcurl -plaintext localhost:50053 list payments.v1.FxService

# PaymentService
grpcurl -plaintext localhost:50054 list payments.v1.PaymentService
```

## Expected Output

List services:

```
$ grpcurl -plaintext localhost:50051 list
grpc.reflection.v1alpha.ServerReflection
payments.v1.UserService
```

Call method:

```json
{
  "user": {
    "user_id": "550e8400-e29b-41d4-a716-446655440000",
    "email": "alice@example.com",
    "name": "Alice",
    "created_at": "1699123456"
  }
}
```

## Validation

```bash
make lesson-8
```

## Common Pitfalls

1. **Reflection not enabled**: `grpcurl` can't discover services
2. **Wrong port**: Services on different ports
3. **TLS**: Use `-plaintext` for insecure, or provide certs
4. **JSON format**: Must match proto message structure
5. **Streaming**: Use `-d` for request, output is stream

### Break Me Exercise

Try calling without reflection enabled:

```bash
grpcurl -plaintext localhost:50051 list
```

**What happens?**
- Error: "Server does not support the reflection API"
- Can't discover services
- Need to know exact service/method names

## Key Takeaways

- Server reflection enables runtime service discovery
- `grpcurl` is like `curl` for gRPC
- Useful for debugging and exploration
- Enable reflection in development, disable in production
- Use `-plaintext` for insecure, provide certs for TLS

## Next Steps

Proceed to [Lesson 9: Retries & Idempotency](lesson-09-retries-idempotency.md) to learn about handling failures and ensuring idempotent operations.
