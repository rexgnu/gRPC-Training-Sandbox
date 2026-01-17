# Lesson 9: Retries & Idempotency

## Objective

Learn how to implement retry logic for transient failures and ensure operations are idempotent to handle retries safely.

## Concepts

### Why Retries?

In distributed systems, failures are common:

- **Transient failures**: Network hiccups, temporary overload
- **Permanent failures**: Invalid request, server bug

**Retry strategy:**
- Retry transient failures (`UNAVAILABLE`, `DEADLINE_EXCEEDED`)
- Don't retry permanent failures (`INVALID_ARGUMENT`, `NOT_FOUND`)

### Retry Policies

**Exponential backoff:**
```
Attempt 1: immediate
Attempt 2: wait 0.5s
Attempt 3: wait 1.0s
Attempt 4: wait 2.0s
```

**Jitter:** Add randomness to prevent thundering herd

### Idempotency

**Idempotent operation:** Same request multiple times = same result

**Example:**
- `GET /user/123` → Always returns same user (idempotent)
- `POST /user` → Creates new user each time (NOT idempotent)
- `POST /user` with idempotency key → Returns same user if key matches (idempotent)

### Idempotency Keys

Client sends unique key with request:

```
Request:
  idempotency_key: "abc-123"
  amount: 100
```

Server:
1. Check if key seen before
2. If yes → return previous result
3. If no → process and store result

## Tasks

### Task 1: Implement Retry Logic

Create retry wrapper:

```python
import time
import grpc
from functools import wraps

def retry_on_transient_failure(max_retries=3, initial_delay=0.5):
    """Retry decorator for transient failures."""
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            last_exception = None
            delay = initial_delay
            
            for attempt in range(max_retries):
                try:
                    return func(*args, **kwargs)
                except grpc.RpcError as e:
                    # Don't retry permanent failures
                    if e.code() in (
                        grpc.StatusCode.INVALID_ARGUMENT,
                        grpc.StatusCode.NOT_FOUND,
                        grpc.StatusCode.PERMISSION_DENIED,
                        grpc.StatusCode.UNAUTHENTICATED,
                    ):
                        raise
                    
                    # Retry transient failures
                    if e.code() in (
                        grpc.StatusCode.UNAVAILABLE,
                        grpc.StatusCode.DEADLINE_EXCEEDED,
                        grpc.StatusCode.RESOURCE_EXHAUSTED,
                    ):
                        last_exception = e
                        if attempt < max_retries - 1:
                            time.sleep(delay)
                            delay *= 2  # Exponential backoff
                            continue
                    
                    raise
            
            raise last_exception
        return wrapper
    return decorator
```

### Task 2: Use Retry in Client

Apply retry to payment initiation:

```python
from clients.lesson_clients import Lesson9Client

client = Lesson9Client(host="localhost", port=50054)

# This client has built-in retry logic
response = client.initiate_payment_with_retry(
    from_user_id="user-1",
    to_user_id="user-2",
    amount="100.00",
    currency="USD",
    description="Payment",
    max_retries=3
)
```

### Task 3: Implement Idempotency

Modify `PaymentService` to handle idempotency keys:

```python
class PaymentService:
    def __init__(self):
        self._payments = {}
        self._idempotency_keys = {}  # key -> payment_id
    
    def initiate_payment(self, ..., idempotency_key=None):
        # Check idempotency
        if idempotency_key:
            existing_payment_id = self._idempotency_keys.get(idempotency_key)
            if existing_payment_id:
                # Return existing payment
                return self._payments[existing_payment_id]
        
        # Create new payment
        payment_id = str(uuid.uuid4())
        payment = Payment(...)
        
        self._payments[payment_id] = payment
        if idempotency_key:
            self._idempotency_keys[idempotency_key] = payment_id
        
        return payment
```

### Task 4: Test Idempotency

Verify same key returns same result:

```python
idempotency_key = str(uuid.uuid4())

# First call
response1 = client.initiate_payment_with_retry(
    ...,
    idempotency_key=idempotency_key
)
payment_id_1 = response1.payment_id

# Retry with same key
response2 = client.initiate_payment_with_retry(
    ...,
    idempotency_key=idempotency_key
)
payment_id_2 = response2.payment_id

# Should be same payment
assert payment_id_1 == payment_id_2
```

### Task 5: Simulate Failures

Enable failure injection in PaymentService:

```python
def serve(port: int = 50054, failure_rate: float = 0.3):
    """Start server with failure injection."""
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    payment_pb2_grpc.add_PaymentServiceServicer_to_server(
        PaymentServiceServicer(failure_rate=failure_rate), server
    )
    server.add_insecure_port(f"[::]:{port}")
    server.start()
    return server
```

In servicer:

```python
def InitiatePayment(self, request, context):
    # Simulate random failures
    import random
    if random.random() < self.failure_rate:
        context.set_code(grpc.StatusCode.UNAVAILABLE)
        context.set_details("Simulated server error")
        return payment_pb2.InitiatePaymentResponse()
    
    # Normal processing...
```

### Task 6: Test Retry with Failures

```python
# Start server with 30% failure rate
# Client should retry and eventually succeed

response = client.initiate_payment_with_retry(
    ...,
    max_retries=5
)
assert response.payment_id is not None
```

## Expected Output

With retries:

```
Attempt 1 failed: UNAVAILABLE
Retrying in 0.5s...
Attempt 2 failed: UNAVAILABLE
Retrying in 1.0s...
Attempt 3 succeeded!
```

With idempotency:

```
First call: payment_id = "pay-123"
Retry with same key: payment_id = "pay-123" (same!)
```

## Validation

```bash
make lesson-9
```

## Common Pitfalls

1. **Retrying permanent failures**: Wastes resources
2. **No idempotency**: Duplicate operations
3. **No backoff**: Thundering herd problem
4. **Idempotency key collision**: Use UUIDs
5. **Not expiring keys**: Memory leak

### Break Me Exercise

Try this (no idempotency):

```python
def InitiatePayment(self, request, context):
    # No idempotency check!
    payment = create_payment(...)
    return payment
```

**What happens?**
- Retry creates duplicate payment
- Money charged twice
- Data inconsistency

## Key Takeaways

- Retry transient failures (`UNAVAILABLE`, `DEADLINE_EXCEEDED`)
- Don't retry permanent failures
- Use exponential backoff with jitter
- Always use idempotency keys for mutating operations
- Idempotency keys prevent duplicate operations

## Next Steps

Proceed to [Lesson 10: Observability](lesson-10-observability.md) to learn about logging, metrics, and tracing.
