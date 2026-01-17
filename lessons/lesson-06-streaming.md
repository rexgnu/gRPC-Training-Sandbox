# Lesson 6: Streaming

## Objective

Learn about gRPC streaming: server streaming, client streaming, and bidirectional streaming. Understand when to use each pattern.

## Concepts

### Streaming Types

gRPC supports four RPC types:

1. **Unary**: One request → One response
2. **Server Streaming**: One request → Stream of responses
3. **Client Streaming**: Stream of requests → One response
4. **Bidirectional Streaming**: Stream of requests ↔ Stream of responses

### Server Streaming

**Use case:** Real-time updates, large datasets

```
Client                    Server
  |                         |
  |--- StreamStatus() ----->|
  |                         |
  |<-- Update 1 ------------|
  |<-- Update 2 ------------|
  |<-- Update 3 ------------|
  |<-- (done) --------------|
  |                         |
```

**Example:** Payment status updates, live feeds, file chunks

### Client Streaming

**Use case:** Batch uploads, efficient bulk operations

```
Client                    Server
  |                         |
  |--- Request 1 ---------->|
  |--- Request 2 ---------->|
  |--- Request 3 ---------->|
  |--- (done) ------------->|
  |                         | (process all)
  |<-- Summary Response ----|
  |                         |
```

**Example:** Batch wallet credits, log uploads, sensor data

### Bidirectional Streaming

**Use case:** Chat, real-time collaboration

```
Client                    Server
  |                         |
  |--- Message 1 ---------->|
  |<-- Response 1 ---------|
  |--- Message 2 ---------->|
  |<-- Response 2 ---------|
  |                         |
```

**Example:** Chat applications, real-time games

## Tasks

### Task 1: Server Streaming - Payment Status

Use `StreamPaymentStatus` to get real-time updates:

```python
from clients.lesson_clients import Lesson6Client

client = Lesson6Client(host="localhost", port=50054)

# Initiate payment first
payment_response = payment_client.initiate_payment(...)
payment_id = payment_response.payment_id

# Stream status updates
for update in client.stream_payment_status(payment_id):
    print(f"Status: {update.status}, Message: {update.message}")
    if update.status == payment_pb2.PAYMENT_STATUS_COMPLETED:
        break
```

### Task 2: Client Streaming - Batch Credits

Send multiple credit requests in one stream:

```python
credits = [
    (100.0, "ref-1"),
    (200.0, "ref-2"),
    (300.0, "ref-3"),
]

response = client.batch_credit(
    user_id="user-123",
    credits=credits,
    currency="USD"
)

print(f"Processed: {response.processed_count}")
print(f"Total: {response.total_amount}")
```

### Task 3: Implement Server Streaming

Examine `services/payment_service/server.py`:

```python
def StreamPaymentStatus(self, request, context):
    payment = self.service.get_payment(request.payment_id)
    if not payment:
        context.set_code(grpc.StatusCode.NOT_FOUND)
        return
    
    # Stream updates
    last_status = None
    while True:
        payment = self.service.get_payment(request.payment_id)
        if payment.status != last_status:
            yield payment_pb2.PaymentStatusUpdate(
                payment_id=payment.payment_id,
                status=payment.status,
                message=f"Status: {payment.status}",
                timestamp=int(time.time()),
            )
            last_status = payment.status
            
            if payment.status == payment_pb2.PAYMENT_STATUS_COMPLETED:
                break
        
        time.sleep(0.5)
        
        if not context.is_active():
            break
```

**Key points:**
- Use `yield` to send multiple responses
- Check `context.is_active()` for client disconnection
- Stop streaming when done

### Task 4: Implement Client Streaming

Examine `services/wallet_service/server.py`:

```python
def BatchCredit(self, request_iterator, context):
    processed_count = 0
    total_amount = 0
    currency = None
    transaction_ids = []
    
    # Iterate over stream of requests
    for request in request_iterator:
        try:
            transaction_id, _ = self.service.credit(
                request.user_id,
                request.amount,
                request.currency,
                request.reference,
            )
            processed_count += 1
            total_amount += float(request.amount)
            currency = request.currency
            transaction_ids.append(transaction_id)
        except ValueError:
            pass  # Skip invalid requests
    
    # Return single response
    return wallet_pb2.BatchCreditResponse(
        processed_count=processed_count,
        total_amount=str(total_amount),
        currency=currency or "USD",
        transaction_ids=transaction_ids,
    )
```

**Key points:**
- Parameter is `request_iterator` (iterable)
- Process each request as it arrives
- Return single response at end

### Task 5: Bidirectional Streaming (Optional)

Create a simple chat service:

```protobuf
service ChatService {
  rpc Chat(stream ChatMessage) returns (stream ChatMessage);
}
```

```python
def Chat(self, request_iterator, context):
    for message in request_iterator:
        # Echo back with timestamp
        response = chat_pb2.ChatMessage(
            text=f"[{time.time()}] {message.text}",
            user="server",
        )
        yield response
```

## Expected Output

Server streaming:

```
Status: PAYMENT_STATUS_PENDING, Message: Payment status changed to PAYMENT_STATUS_PENDING
Status: PAYMENT_STATUS_PROCESSING, Message: Payment status changed to PAYMENT_STATUS_PROCESSING
Status: PAYMENT_STATUS_COMPLETED, Message: Payment status changed to PAYMENT_STATUS_COMPLETED
```

Client streaming:

```
Processed: 3
Total: 600.0
Transaction IDs: ['tx-1', 'tx-2', 'tx-3']
```

## Validation

```bash
make lesson-6
```

## Common Pitfalls

1. **Not checking context.is_active()**: Wasted work after client disconnects
2. **Infinite loops**: Server streaming must eventually stop
3. **Not handling errors**: Stream can fail mid-way
4. **Memory issues**: Don't buffer entire stream in memory
5. **Client not consuming**: Client must read all responses

### Break Me Exercise

Try this (missing context check):

```python
def StreamStatus(self, request, context):
    while True:
        status = get_status()
        yield status  # Never checks if client disconnected!
        time.sleep(1)
```

**What happens?**
- Server keeps streaming even if client disconnected
- Wasted resources
- No way to stop

## Key Takeaways

- **Server streaming**: One request → many responses (use `yield`)
- **Client streaming**: Many requests → one response (iterate `request_iterator`)
- **Bidirectional**: Many ↔ many (combine both)
- Always check `context.is_active()` in loops
- Use streaming for real-time updates, batch operations, large data

## Next Steps

Proceed to [Lesson 7: Interceptors](lesson-07-interceptors.md) to learn about middleware for logging, auth, and metrics.
