# Lesson 5: Metadata

## Objective

Learn how to use gRPC metadata for request IDs, correlation IDs, authentication tokens, and other cross-cutting concerns.

## Concepts

### What is Metadata?

Metadata is key-value pairs sent with every RPC call. It's like HTTP headers:

```
Request Metadata:
  request-id: abc-123
  authorization: Bearer token-xyz
  correlation-id: req-456
```

**Common uses:**
- Request tracing (request-id, correlation-id)
- Authentication (authorization token)
- Feature flags
- Client version info
- Custom headers

### Metadata Format

Metadata is a list of tuples: `(key, value)`

```python
metadata = [
    ("request-id", "abc-123"),
    ("authorization", "Bearer token-xyz"),
]
```

**Rules:**
- Keys are case-insensitive (converted to lowercase)
- Keys can contain letters, numbers, `-`, `_`
- Values are strings (or bytes)
- Multiple values for same key are allowed

### Sending Metadata (Client)

```python
metadata = [
    ("request-id", str(uuid.uuid4())),
    ("authorization", f"Bearer {token}"),
]

response = stub.SomeRPC(request, metadata=metadata)
```

### Reading Metadata (Server)

```python
def SomeRPC(self, request, context):
    # Get all metadata
    metadata = dict(context.invocation_metadata())
    
    # Get specific value
    request_id = None
    for key, value in context.invocation_metadata():
        if key == "request-id":
            request_id = value
            break
    
    # Or use dict lookup (case-insensitive)
    auth_header = metadata.get("authorization", "")
```

### Sending Metadata (Server Response)

```python
def SomeRPC(self, request, context):
    # Send initial metadata (before response)
    context.send_initial_metadata([
        ("server-version", "1.0.0"),
    ])
    
    # Send trailing metadata (with response)
    context.set_trailing_metadata([
        ("processing-time-ms", "42"),
    ])
    
    return response
```

## Tasks

### Task 1: Add Request ID to Client

Modify client to send request ID:

```python
from clients.lesson_clients import Lesson5Client
import uuid

client = Lesson5Client(host="localhost", port=50051)

request_id = str(uuid.uuid4())
user = client.create_user_with_metadata(
    email="alice@example.com",
    name="Alice",
    request_id=request_id
)
```

### Task 2: Read Metadata on Server

Modify server to log request ID:

```python
def CreateUser(self, request, context):
    # Extract request ID from metadata
    request_id = None
    for key, value in context.invocation_metadata():
        if key.lower() == "request-id":
            request_id = value
            break
    
    if request_id:
        print(f"Request ID: {request_id}")
    
    user = self.service.create_user(request.email, request.name)
    return user_pb2.CreateUserResponse(user=user)
```

### Task 3: Add Authentication

Add auth token validation:

```python
def CreateUser(self, request, context):
    # Extract auth token
    auth_token = None
    for key, value in context.invocation_metadata():
        if key.lower() == "authorization":
            # Extract token from "Bearer <token>"
            parts = value.split()
            if len(parts) == 2 and parts[0].lower() == "bearer":
                auth_token = parts[1]
            break
    
    # Validate token
    if not auth_token or not self.is_valid_token(auth_token):
        context.set_code(grpc.StatusCode.UNAUTHENTICATED)
        context.set_details("Invalid or missing authentication token")
        return user_pb2.CreateUserResponse()
    
    user = self.service.create_user(request.email, request.name)
    return user_pb2.CreateUserResponse(user=user)

def is_valid_token(self, token: str) -> bool:
    # Simple validation (in production, verify JWT, etc.)
    return token == "valid-token-123"
```

### Task 4: Propagate Correlation ID

In microservices, propagate correlation ID:

```python
# Client
correlation_id = str(uuid.uuid4())
metadata = [("correlation-id", correlation_id)]
response_a = service_a_stub.Operation(request_a, metadata=metadata)

# Service A calls Service B (propagate)
metadata_b = [("correlation-id", correlation_id)]
response_b = service_b_stub.Operation(request_b, metadata=metadata_b)
```

### Task 5: Test Metadata

```python
# Test with valid token
user = client.create_user_with_metadata(
    email="alice@example.com",
    name="Alice",
    auth_token="valid-token-123"
)
assert user.email == "alice@example.com"

# Test with invalid token
try:
    user = client.create_user_with_metadata(
        email="bob@example.com",
        name="Bob",
        auth_token="invalid-token"
    )
except grpc.RpcError as e:
    assert e.code() == grpc.StatusCode.UNAUTHENTICATED
```

## Expected Output

When reading metadata on server:

```
Request ID: 550e8400-e29b-41d4-a716-446655440000
Creating user: alice@example.com
```

## Validation

```bash
make lesson-5
```

## Common Pitfalls

1. **Case sensitivity**: Keys are lowercased, but values aren't
2. **Missing metadata**: Always check if key exists
3. **Not propagating**: Correlation IDs get lost in microservices
4. **Token format**: "Bearer <token>" vs just "<token>"
5. **Security**: Don't log sensitive tokens

### Break Me Exercise

Try this (wrong auth check):

```python
def CreateUser(self, request, context):
    # Missing metadata check!
    auth_token = context.invocation_metadata()["authorization"]  # KeyError if missing
    
    if auth_token != "valid-token":
        context.set_code(grpc.StatusCode.UNAUTHENTICATED)
        return
```

**What happens?**
- KeyError if authorization header missing
- Server crashes instead of returning UNAUTHENTICATED

## Key Takeaways

- Metadata = key-value pairs (like HTTP headers)
- Use for tracing, auth, feature flags
- Always check if metadata exists before accessing
- Propagate correlation IDs across services
- Keys are case-insensitive, values are strings

## Next Steps

Proceed to [Lesson 6: Streaming](lesson-06-streaming.md) to learn about server, client, and bidirectional streaming.
