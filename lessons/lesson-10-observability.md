# Lesson 10: Observability

## Objective

Learn how to add observability to gRPC services: structured logging, Prometheus metrics, and distributed tracing with OpenTelemetry.

## Concepts

### Observability Pillars

1. **Logs**: What happened (events, errors)
2. **Metrics**: How much/how often (counters, gauges, histograms)
3. **Traces**: Where time was spent (request flow across services)

### Structured Logging

**Structured logs** use JSON format for easy parsing:

```json
{
  "timestamp": "2024-01-01T12:00:00Z",
  "level": "INFO",
  "service": "UserService",
  "method": "CreateUser",
  "request_id": "abc-123",
  "duration_ms": 42,
  "message": "User created successfully"
}
```

**Benefits:**
- Easy to query (Elasticsearch, Splunk)
- Consistent format
- Rich context

### Prometheus Metrics

**Metrics types:**
- **Counter**: Incrementing value (requests, errors)
- **Gauge**: Value that goes up/down (active connections)
- **Histogram**: Distribution of values (latency)

**Example:**
```python
from prometheus_client import Counter, Histogram

requests_total = Counter('grpc_requests_total', 'Total requests', ['method', 'status'])
request_duration = Histogram('grpc_request_duration_seconds', 'Request duration', ['method'])
```

### Distributed Tracing

**Tracing** shows request flow across services:

```
Trace: abc-123
├─ UserService.CreateUser (10ms)
│  └─ Database.Insert (5ms)
└─ WalletService.Credit (8ms)
   └─ Database.Update (3ms)
```

**OpenTelemetry** provides standard tracing API.

## Tasks

### Task 1: Structured Logging

Add structured logging:

```python
import json
import logging
import time

class StructuredLogger:
    def __init__(self, service_name: str):
        self.service_name = service_name
        self.logger = logging.getLogger(service_name)
    
    def log_request(self, method: str, request_id: str, **kwargs):
        log_entry = {
            "timestamp": time.time(),
            "level": "INFO",
            "service": self.service_name,
            "method": method,
            "request_id": request_id,
            **kwargs
        }
        self.logger.info(json.dumps(log_entry))
    
    def log_response(self, method: str, request_id: str, duration_ms: float, **kwargs):
        log_entry = {
            "timestamp": time.time(),
            "level": "INFO",
            "service": self.service_name,
            "method": method,
            "request_id": request_id,
            "duration_ms": duration_ms,
            **kwargs
        }
        self.logger.info(json.dumps(log_entry))
```

Use in server:

```python
logger = StructuredLogger("UserService")

def CreateUser(self, request, context):
    request_id = extract_request_id(context)
    start_time = time.time()
    
    logger.log_request("CreateUser", request_id, email=request.email)
    
    user = self.service.create_user(request.email, request.name)
    
    duration_ms = (time.time() - start_time) * 1000
    logger.log_response("CreateUser", request_id, duration_ms, user_id=user.user_id)
    
    return user_pb2.CreateUserResponse(user=user)
```

### Task 2: Prometheus Metrics

Add metrics endpoint:

```python
from prometheus_client import Counter, Histogram, start_http_server

# Define metrics
requests_total = Counter(
    'grpc_requests_total',
    'Total gRPC requests',
    ['service', 'method', 'status']
)

request_duration = Histogram(
    'grpc_request_duration_seconds',
    'Request duration',
    ['service', 'method']
)

# Start metrics server
start_http_server(9090)  # Prometheus scrapes from :9090/metrics
```

Update interceptor:

```python
def metrics_interceptor(request, metadata, handler, method_name):
    start_time = time.time()
    try:
        response = handler(request, metadata)
        duration = time.time() - start_time
        
        requests_total.labels(
            service="UserService",
            method=method_name,
            status="success"
        ).inc()
        
        request_duration.labels(
            service="UserService",
            method=method_name
        ).observe(duration)
        
        return response
    except grpc.RpcError as e:
        requests_total.labels(
            service="UserService",
            method=method_name,
            status=e.code().name
        ).inc()
        raise
```

### Task 3: OpenTelemetry Tracing

Add tracing:

```python
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import ConsoleSpanExporter, BatchSpanProcessor
from opentelemetry.instrumentation.grpc import GrpcInstrumentorClient, GrpcInstrumentorServer

# Setup tracing
trace.set_tracer_provider(TracerProvider())
tracer = trace.get_tracer(__name__)

# Add span processor
span_processor = BatchSpanProcessor(ConsoleSpanExporter())
trace.get_tracer_provider().add_span_processor(span_processor)

# Instrument gRPC
GrpcInstrumentorServer().instrument()
GrpcInstrumentorClient().instrument()
```

Use in code:

```python
def CreateUser(self, request, context):
    with tracer.start_as_current_span("CreateUser") as span:
        span.set_attribute("user.email", request.email)
        
        user = self.service.create_user(request.email, request.name)
        
        span.set_attribute("user.id", user.user_id)
        span.set_status(trace.Status(trace.StatusCode.OK))
        
        return user_pb2.CreateUserResponse(user=user)
```

### Task 4: View Metrics

Access Prometheus metrics:

```bash
curl http://localhost:9090/metrics
```

Example output:
```
# HELP grpc_requests_total Total gRPC requests
# TYPE grpc_requests_total counter
grpc_requests_total{method="CreateUser",service="UserService",status="success"} 42.0

# HELP grpc_request_duration_seconds Request duration
# TYPE grpc_request_duration_seconds histogram
grpc_request_duration_seconds_bucket{method="CreateUser",service="UserService",le="0.005"} 10.0
grpc_request_duration_seconds_bucket{method="CreateUser",service="UserService",le="0.01"} 20.0
```

### Task 5: View Traces

Traces are exported to console (or Jaeger/Zipkin in production):

```
Span(name=CreateUser, context=SpanContext(...))
  Attributes:
    user.email: alice@example.com
    user.id: 550e8400-...
  Status: StatusCode.OK
  Duration: 0.042s
```

## Expected Output

Structured logs:

```json
{"timestamp": 1699123456.789, "level": "INFO", "service": "UserService", "method": "CreateUser", "request_id": "abc-123", "email": "alice@example.com"}
{"timestamp": 1699123456.831, "level": "INFO", "service": "UserService", "method": "CreateUser", "request_id": "abc-123", "duration_ms": 42.0, "user_id": "550e8400-..."}
```

Metrics endpoint:

```
# Prometheus metrics at http://localhost:9090/metrics
```

## Validation

```bash
make lesson-10
```

## Common Pitfalls

1. **Logging too much**: Performance impact
2. **Not using structured logs**: Hard to query
3. **Missing context**: Logs without request_id
4. **Metrics cardinality**: Too many label combinations
5. **Tracing overhead**: Can be expensive

### Break Me Exercise

Try this (unstructured logging):

```python
def CreateUser(self, request, context):
    print(f"Creating user {request.email}")  # Unstructured!
    user = self.service.create_user(request.email, request.name)
    print(f"Created {user.user_id}")  # No context!
    return response
```

**What happens?**
- Can't query logs effectively
- Missing request_id for correlation
- Hard to debug in production

## Key Takeaways

- **Logs**: Structured JSON with context (request_id, method)
- **Metrics**: Prometheus counters, gauges, histograms
- **Traces**: OpenTelemetry for distributed tracing
- Use interceptors for cross-cutting observability
- Export metrics on separate port (9090)

## Next Steps

Proceed to [Lesson 11: Security](lesson-11-security.md) to learn about TLS and mTLS.
