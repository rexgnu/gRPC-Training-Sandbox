# Lesson 4: Error Handling

## Objective

Learn how to handle errors in gRPC using status codes, error details, and proper error propagation. Understand the difference between application errors and transport errors.

## Concepts

### gRPC Status Codes

gRPC uses a standard set of status codes (similar to HTTP):

| Code | Name | When to Use |
|------|------|-------------|
| `OK` | Success | Operation succeeded |
| `CANCELLED` | Cancelled | Operation cancelled |
| `INVALID_ARGUMENT` | Invalid Argument | Client sent bad data |
| `NOT_FOUND` | Not Found | Resource doesn't exist |
| `ALREADY_EXISTS` | Already Exists | Resource already exists |
| `PERMISSION_DENIED` | Permission Denied | Not authorized |
| `UNAUTHENTICATED` | Unauthenticated | Missing/invalid auth |
| `RESOURCE_EXHAUSTED` | Resource Exhausted | Rate limit, quota |
| `FAILED_PRECONDITION` | Failed Precondition | System state invalid |
| `ABORTED` | Aborted | Concurrency conflict |
| `OUT_OF_RANGE` | Out of Range | Value out of range |
| `UNIMPLEMENTED` | Unimplemented | Method not implemented |
| `INTERNAL` | Internal | Server bug |
| `UNAVAILABLE` | Unavailable | Service down |
| `DEADLINE_EXCEEDED` | Deadline Exceeded | Timeout |
| `DATA_LOSS` | Data Loss | Unrecoverable data loss |

### Setting Errors on Server

```python
import grpc

def GetUser(self, request, context):
    user = self.service.get_user(request.user_id)
    if not user:
        context.set_code(grpc.StatusCode.NOT_FOUND)
        context.set_details(f"User {request.user_id} not found")
        return user_pb2.GetUserResponse()
    
    return user_pb2.GetUserResponse(user=user)
```

### Handling Errors on Client

```python
import grpc

try:
    response = stub.GetUser(request)
except grpc.RpcError as e:
    if e.code() == grpc.StatusCode.NOT_FOUND:
        print("User not found")
    elif e.code() == grpc.StatusCode.INVALID_ARGUMENT:
        print("Invalid request")
    else:
        print(f"Error: {e.code()} - {e.details()}")
```

### Rich Error Details

gRPC supports structured error details:

```python
from google.rpc import error_details_pb2
from google.protobuf import any_pb2

# Create error detail
bad_request = error_details_pb2.BadRequest()
bad_request.field_violations.add(
    field="email",
    description="Invalid email format"
)

# Attach to context
detail = any_pb2.Any()
detail.Pack(bad_request)
context.set_code(grpc.StatusCode.INVALID_ARGUMENT)
context.add_error_details(detail)
```

## Tasks

### Task 1: Return NOT_FOUND

Modify `UserService.GetUser` to return `NOT_FOUND`:

```python
def GetUser(self, request, context):
    user = self.service.get_user(request.user_id)
    if not user:
        context.set_code(grpc.StatusCode.NOT_FOUND)
        context.set_details(f"User {request.user_id} not found")
        return user_pb2.GetUserResponse()
    return user_pb2.GetUserResponse(user=user)
```

### Task 2: Return INVALID_ARGUMENT

Modify `WalletService.Debit` to return `INVALID_ARGUMENT`:

```python
def Debit(self, request, context):
    try:
        transaction_id, new_balance = self.service.debit(
            request.user_id,
            request.amount,
            request.currency,
            request.reference,
        )
        return wallet_pb2.DebitResponse(...)
    except ValueError as e:
        context.set_code(grpc.StatusCode.INVALID_ARGUMENT)
        context.set_details(str(e))
        return wallet_pb2.DebitResponse()
```

### Task 3: Handle Errors on Client

Create error handling:

```python
import grpc

def get_user_safe(client, user_id):
    try:
        return client.get_user(user_id)
    except grpc.RpcError as e:
        if e.code() == grpc.StatusCode.NOT_FOUND:
            print(f"User {user_id} not found")
            return None
        elif e.code() == grpc.StatusCode.INVALID_ARGUMENT:
            print(f"Invalid argument: {e.details()}")
            return None
        else:
            raise  # Re-raise unexpected errors
```

### Task 4: Test Error Cases

```python
# Test NOT_FOUND
try:
    user = client.get_user("nonexistent-id")
except grpc.RpcError as e:
    assert e.code() == grpc.StatusCode.NOT_FOUND

# Test INVALID_ARGUMENT
try:
    wallet_client.debit(user_id="user1", amount="-100", currency="USD", reference="test")
except grpc.RpcError as e:
    assert e.code() == grpc.StatusCode.INVALID_ARGUMENT
```

### Task 5: Add Error Details (Optional)

For advanced error details:

```python
from google.rpc import error_details_pb2

def GetUser(self, request, context):
    user = self.service.get_user(request.user_id)
    if not user:
        # Add structured error detail
        error_info = error_details_pb2.ErrorInfo(
            reason="USER_NOT_FOUND",
            domain="payments.v1",
            metadata={"user_id": request.user_id}
        )
        context.set_code(grpc.StatusCode.NOT_FOUND)
        context.set_details(f"User {request.user_id} not found")
        # Note: error_details requires grpcio-status package
        return user_pb2.GetUserResponse()
    return user_pb2.GetUserResponse(user=user)
```

## Expected Output

When user not found:

```python
>>> client.get_user("nonexistent")
Traceback (most recent call last):
  ...
grpc._channel._InactiveRpcError: <_InactiveRpcError of RPC that terminated with:
    status = StatusCode.NOT_FOUND
    details = "User nonexistent not found"
>
```

## Validation

```bash
make lesson-4
```

## Common Pitfalls

1. **Returning empty response on error**: Always set code and details
2. **Using wrong status code**: `INTERNAL` for client errors
3. **Not handling errors on client**: Crashes instead of graceful handling
4. **Swallowing errors**: Log but don't hide errors
5. **Not providing details**: Hard to debug without error messages

### Break Me Exercise

Try this (wrong status code):

```python
def GetUser(self, request, context):
    user = self.service.get_user(request.user_id)
    if not user:
        context.set_code(grpc.StatusCode.INTERNAL)  # WRONG!
        context.set_details("User not found")
        return user_pb2.GetUserResponse()
```

**Why is this wrong?**
- `INTERNAL` means server bug, not client error
- Client can't distinguish between "not found" and "server error"
- Monitoring will show false positives

## Key Takeaways

- Use appropriate status codes (NOT_FOUND, INVALID_ARGUMENT, etc.)
- Always set `context.set_code()` and `context.set_details()`
- Handle errors on client with try/except
- Don't use `INTERNAL` for expected errors
- Provide clear error messages for debugging

## Next Steps

Proceed to [Lesson 5: Metadata](lesson-05-metadata.md) to learn about request IDs, correlation IDs, and authentication.
