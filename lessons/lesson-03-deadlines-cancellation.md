# Lesson 3: Deadlines & Cancellation

## Objective

Learn how to handle timeouts and cancellation in gRPC using deadlines and context cancellation. Understand why this is critical for production systems.

## Concepts

### Why Deadlines Matter

In distributed systems, operations can hang indefinitely. Deadlines ensure:

- **Resource protection**: Don't wait forever
- **User experience**: Fail fast, retry, or show errors
- **Cascading failures prevention**: Don't propagate delays

### Deadlines vs Timeouts

- **Deadline**: Absolute time when operation must complete
- **Timeout**: Duration to wait (relative)

gRPC uses **deadlines** (absolute timestamps).

### How Deadlines Work

```
Client                    Server
  |                         |
  |--- RPC (deadline: T+5s)->|
  |                         | (process)
  |                         | (if > 5s: DEADLINE_EXCEEDED)
  |<-- Error --------------|
  |                         |
```

**Client sets deadline:**
```python
deadline = time.time() + 5.0  # 5 seconds from now
response = stub.SomeRPC(request, timeout=5.0)
```

**Server checks deadline:**
```python
if context.deadline_remaining() < 0:
    context.set_code(grpc.StatusCode.DEADLINE_EXCEEDED)
    return
```

### Context Cancellation

gRPC uses context for cancellation:

```python
import contextlib

with contextlib.ExitStack() as stack:
    channel = grpc.insecure_channel("localhost:50051")
    stack.callback(channel.close)
    
    # If exception occurs, channel is closed
    stub = UserServiceStub(channel)
    response = stub.CreateUser(request, timeout=5.0)
```

## Tasks

### Task 1: Set a Deadline on Client

Modify your client to set a deadline:

```python
from clients.lesson_clients import Lesson3Client
import time

client = Lesson3Client(host="localhost", port=50051)

# Set 5 second deadline
user = client.create_user_with_deadline(
    email="alice@example.com",
    name="Alice",
    timeout_seconds=5.0
)
```

### Task 2: Handle Deadline Exceeded

What happens if the server takes too long?

```python
import grpc

try:
    user = client.create_user_with_deadline(
        email="slow@example.com",
        name="Slow",
        timeout_seconds=1.0  # Very short deadline
    )
except grpc.RpcError as e:
    if e.code() == grpc.StatusCode.DEADLINE_EXCEEDED:
        print("Request timed out!")
    else:
        print(f"Other error: {e}")
```

### Task 3: Server Respects Context

Modify the server to check context cancellation:

```python
def CreateUser(self, request, context):
    # Check if deadline already passed
    if context.deadline_remaining() is not None:
        remaining = context.deadline_remaining()
        if remaining.total_seconds() < 0:
            context.set_code(grpc.StatusCode.DEADLINE_EXCEEDED)
            context.set_details("Deadline exceeded")
            return user_pb2.CreateUserResponse()
    
    # Simulate slow operation
    time.sleep(2)  # This might exceed deadline
    
    # Check again before returning
    if not context.is_active():
        return user_pb2.CreateUserResponse()
    
    user = self.service.create_user(request.email, request.name)
    return user_pb2.CreateUserResponse(user=user)
```

### Task 4: Test Cancellation

Create a test that cancels a long-running operation:

```python
import threading
import time

def cancel_after_delay(context, delay):
    time.sleep(delay)
    context.cancel()

# Start operation
context = grpc.ServerContext()
thread = threading.Thread(target=cancel_after_delay, args=(context, 1.0))
thread.start()

# Long operation
try:
    result = long_operation(context)
except grpc.RpcError as e:
    assert e.code() == grpc.StatusCode.CANCELLED
```

### Task 5: Propagate Deadlines

In a microservices architecture, propagate deadlines:

```python
# Client sets deadline
deadline = time.time() + 10.0

# Service A calls Service B
# Pass remaining deadline
remaining = deadline - time.time()
response_b = service_b_stub.Operation(request_b, timeout=remaining)
```

## Expected Output

When deadline is exceeded:

```
grpc._channel._InactiveRpcError: <_InactiveRpcError of RPC that terminated with:
    status = StatusCode.DEADLINE_EXCEEDED
    details = "Deadline exceeded"
>
```

## Validation

```bash
make lesson-3
```

## Common Pitfalls

1. **Not setting deadlines**: Operations can hang forever
2. **Deadlines too short**: Unnecessary failures
3. **Deadlines too long**: Poor user experience
4. **Not checking context.is_active()**: Wasted work after cancellation
5. **Not propagating deadlines**: Cascading timeouts

### Break Me Exercise

Try this server code (missing deadline check):

```python
def SlowOperation(self, request, context):
    time.sleep(10)  # Long operation
    # Never checks if deadline passed!
    return response
```

**What happens?**
- Client times out after deadline
- Server continues processing (wasted resources)
- Response is discarded

## Key Takeaways

- Always set deadlines on client calls
- Servers should check `context.deadline_remaining()`
- Use `context.is_active()` before expensive operations
- Propagate deadlines in microservices
- Deadlines prevent resource leaks and cascading failures

## Next Steps

Proceed to [Lesson 4: Error Handling](lesson-04-error-handling.md) to learn about gRPC status codes and error details.
