# Lesson 7: Interceptors

## Objective

Learn how to use gRPC interceptors (middleware) for cross-cutting concerns like logging, authentication, and metrics.

## Concepts

### What are Interceptors?

Interceptors are middleware that wrap RPC calls. They execute before/after the actual RPC:

```
Client                    Interceptor              Server
  |                           |                      |
  |--- RPC() ---------------->|                      |
  |                           |--- RPC() ----------->|
  |                           |                      | (process)
  |                           |<-- Response ---------|
  |<-- Response --------------|                      |
  |                           |                      |
```

**Common uses:**
- Logging (request/response)
- Authentication/authorization
- Metrics collection
- Rate limiting
- Request tracing

### Types of Interceptors

1. **Unary Interceptor**: For unary RPCs
2. **Stream Interceptor**: For streaming RPCs

### Unary Interceptor Signature

```python
def unary_interceptor(request, metadata, handler, method_name):
    # Pre-processing
    print(f"Calling {method_name}")
    
    # Call next handler
    response = handler(request, metadata)
    
    # Post-processing
    print(f"Response received")
    
    return response
```

### Stream Interceptor Signature

```python
def stream_interceptor(request_or_iterator, metadata, handler, method_name):
    # Pre-processing
    print(f"Starting stream: {method_name}")
    
    # Call next handler
    response_stream = handler(request_or_iterator, metadata)
    
    # Post-processing (wrap response stream)
    for response in response_stream:
        print(f"Streaming response")
        yield response
```

## Tasks

### Task 1: Logging Interceptor

Create a logging interceptor:

```python
import logging
import time

logger = logging.getLogger(__name__)

def logging_interceptor(request, metadata, handler, method_name):
    """Log request and response."""
    start_time = time.time()
    
    logger.info(f"RPC call: {method_name}")
    logger.debug(f"Request: {request}")
    logger.debug(f"Metadata: {dict(metadata)}")
    
    try:
        response = handler(request, metadata)
        duration = time.time() - start_time
        logger.info(f"RPC {method_name} completed in {duration:.3f}s")
        return response
    except Exception as e:
        duration = time.time() - start_time
        logger.error(f"RPC {method_name} failed after {duration:.3f}s: {e}")
        raise
```

### Task 2: Auth Interceptor

Create an authentication interceptor:

```python
import grpc

def auth_interceptor(request, metadata, handler, method_name):
    """Validate authentication token."""
    # Extract token from metadata
    auth_token = None
    for key, value in metadata:
        if key.lower() == "authorization":
            parts = value.split()
            if len(parts) == 2 and parts[0].lower() == "bearer":
                auth_token = parts[1]
            break
    
    # Validate token
    if not auth_token or not is_valid_token(auth_token):
        raise grpc.RpcError(
            grpc.StatusCode.UNAUTHENTICATED,
            "Invalid or missing authentication token"
        )
    
    # Call next handler
    return handler(request, metadata)

def is_valid_token(token: str) -> bool:
    return token == "valid-token-123"
```

### Task 3: Metrics Interceptor

Create a metrics interceptor:

```python
from collections import defaultdict

# Simple in-memory metrics (use Prometheus in production)
metrics = defaultdict(int)

def metrics_interceptor(request, metadata, handler, method_name):
    """Collect metrics."""
    metrics[f"{method_name}_requests"] += 1
    
    start_time = time.time()
    try:
        response = handler(request, metadata)
        duration = time.time() - start_time
        metrics[f"{method_name}_success"] += 1
        metrics[f"{method_name}_duration"] += duration
        return response
    except grpc.RpcError as e:
        metrics[f"{method_name}_errors"] += 1
        metrics[f"{method_name}_error_{e.code().name}"] += 1
        raise
```

### Task 4: Register Interceptors

Register interceptors on server:

```python
from grpc import ServerInterceptor

class LoggingInterceptor(ServerInterceptor):
    def intercept_unary_unary(self, continuation, handler, request, metadata):
        return logging_interceptor(request, metadata, continuation, handler.method_name)

# Create server with interceptors
server = grpc.server(
    futures.ThreadPoolExecutor(max_workers=10),
    interceptors=[LoggingInterceptor(), AuthInterceptor(), MetricsInterceptor()]
)
```

Or use function-based interceptors:

```python
from grpc_interceptor import ServerInterceptor

class LoggingInterceptor(ServerInterceptor):
    def intercept(self, method, request, context, method_name):
        logger.info(f"Calling {method_name}")
        return method(request, context)
```

### Task 5: Client-Side Interceptor

Add interceptors to client:

```python
def client_logging_interceptor(request, metadata, handler, method_name):
    print(f"Client calling: {method_name}")
    response = handler(request, metadata)
    print(f"Client received response")
    return response

# Create channel with interceptor
channel = grpc.intercept_channel(
    grpc.insecure_channel("localhost:50051"),
    client_logging_interceptor
)
```

## Expected Output

With logging interceptor:

```
INFO: RPC call: CreateUser
DEBUG: Request: email: "alice@example.com" name: "Alice"
DEBUG: Metadata: {'request-id': 'abc-123'}
INFO: RPC CreateUser completed in 0.002s
```

## Validation

```bash
make lesson-7
```

## Common Pitfalls

1. **Order matters**: Interceptors execute in registration order
2. **Not re-raising errors**: Swallow exceptions accidentally
3. **Performance**: Interceptors add overhead
4. **Streaming**: More complex for streaming RPCs
5. **Metadata mutation**: Be careful modifying metadata

### Break Me Exercise

Try this (swallowing errors):

```python
def bad_interceptor(request, metadata, handler, method_name):
    try:
        return handler(request, metadata)
    except Exception:
        return None  # Swallows all errors!
```

**What happens?**
- Errors are hidden
- Client gets None instead of error
- Hard to debug

## Key Takeaways

- Interceptors = middleware for cross-cutting concerns
- Use for logging, auth, metrics, tracing
- Register on server and/or client
- Order matters (first registered = outermost)
- Don't swallow exceptions

## Next Steps

Proceed to [Lesson 8: Reflection & Tooling](lesson-08-reflection-tooling.md) to learn about server reflection and grpcurl.
