# Lesson 12: Performance

## Objective

Learn performance optimization techniques for gRPC: connection reuse, concurrency, message compression, and benchmarking.

## Concepts

### Connection Reuse

**Problem:** Creating new connections is expensive

**Solution:** Reuse connections (channels)

```python
# BAD: New channel per request
for i in range(100):
    channel = grpc.insecure_channel("localhost:50051")
    stub = UserServiceStub(channel)
    stub.CreateUser(request)
    channel.close()  # Expensive!

# GOOD: Reuse channel
channel = grpc.insecure_channel("localhost:50051")
stub = UserServiceStub(channel)
for i in range(100):
    stub.CreateUser(request)  # Reuses connection
channel.close()
```

### Concurrency

**Sequential:**
```
Request 1: [========] 100ms
Request 2:          [========] 100ms
Request 3:                   [========] 100ms
Total: 300ms
```

**Concurrent:**
```
Request 1: [========] 100ms
Request 2: [========] 100ms
Request 3: [========] 100ms
Total: 100ms
```

### Message Compression

**Compression reduces payload size:**
- **gzip**: Good compression, moderate CPU
- **deflate**: Similar to gzip
- **snappy**: Fast, less compression

**Trade-off:** CPU vs bandwidth

### Keep-Alive

**Keep connections alive:**
```python
options = [
    ('grpc.keepalive_time_ms', 10000),
    ('grpc.keepalive_timeout_ms', 5000),
    ('grpc.keepalive_permit_without_calls', True),
]
channel = grpc.insecure_channel("localhost:50051", options=options)
```

## Tasks

### Task 1: Connection Reuse

Create a connection pool:

```python
class ConnectionPool:
    def __init__(self, host: str, port: int, max_connections: int = 10):
        self.host = host
        self.port = port
        self.max_connections = max_connections
        self._channels = []
    
    def get_channel(self):
        if not self._channels:
            channel = grpc.insecure_channel(f"{self.host}:{self.port}")
            self._channels.append(channel)
        return self._channels[0]
    
    def close_all(self):
        for channel in self._channels:
            channel.close()
        self._channels.clear()

# Use pool
pool = ConnectionPool("localhost", 50051)
channel = pool.get_channel()
stub = UserServiceStub(channel)
# Reuse stub for multiple calls
```

### Task 2: Concurrent Requests

Use ThreadPoolExecutor:

```python
from concurrent.futures import ThreadPoolExecutor, as_completed

def create_user_concurrent(users: list):
    channel = grpc.insecure_channel("localhost:50051")
    stub = user_pb2_grpc.UserServiceStub(channel)
    
    def create_one(user_data):
        email, name = user_data
        request = user_pb2.CreateUserRequest(email=email, name=name)
        return stub.CreateUser(request)
    
    with ThreadPoolExecutor(max_workers=10) as executor:
        futures = [executor.submit(create_one, user) for user in users]
        results = [f.result() for f in as_completed(futures)]
    
    channel.close()
    return results
```

Or use asyncio:

```python
import asyncio
import grpc.aio

async def create_users_async(users: list):
    channel = grpc.aio.insecure_channel("localhost:50051")
    stub = user_pb2_grpc.UserServiceStub(channel)
    
    async def create_one(user_data):
        email, name = user_data
        request = user_pb2.CreateUserRequest(email=email, name=name)
        return await stub.CreateUser(request)
    
    tasks = [create_one(user) for user in users]
    results = await asyncio.gather(*tasks)
    
    await channel.close()
    return results
```

### Task 3: Message Compression

Enable compression:

```python
# Server side
compression = grpc.Compression.Gzip
server = grpc.server(
    futures.ThreadPoolExecutor(max_workers=10),
    compression=compression
)

# Client side
channel = grpc.insecure_channel(
    "localhost:50051",
    options=[('grpc.default_compression_algorithm', grpc.Compression.Gzip)]
)
```

### Task 4: Benchmarking

Create benchmark script:

```python
import time
import statistics

def benchmark(func, iterations=100):
    """Benchmark a function."""
    times = []
    for _ in range(iterations):
        start = time.time()
        func()
        times.append(time.time() - start)
    
    return {
        "mean": statistics.mean(times),
        "median": statistics.median(times),
        "p95": statistics.quantiles(times, n=20)[18],  # 95th percentile
        "p99": statistics.quantiles(times, n=100)[98],  # 99th percentile
        "min": min(times),
        "max": max(times),
    }

# Benchmark sequential
def sequential_test():
    channel = grpc.insecure_channel("localhost:50051")
    stub = user_pb2_grpc.UserServiceStub(channel)
    for i in range(10):
        stub.CreateUser(user_pb2.CreateUserRequest(
            email=f"user{i}@example.com",
            name=f"User {i}"
        ))
    channel.close()

# Benchmark concurrent
def concurrent_test():
    from concurrent.futures import ThreadPoolExecutor
    channel = grpc.insecure_channel("localhost:50051")
    stub = user_pb2_grpc.UserServiceStub(channel)
    
    def create_one(i):
        return stub.CreateUser(user_pb2.CreateUserRequest(
            email=f"user{i}@example.com",
            name=f"User {i}"
        ))
    
    with ThreadPoolExecutor(max_workers=10) as executor:
        list(executor.map(create_one, range(10)))
    
    channel.close()

# Compare
seq_stats = benchmark(sequential_test, iterations=10)
concurrent_stats = benchmark(concurrent_test, iterations=10)

print(f"Sequential: {seq_stats}")
print(f"Concurrent: {concurrent_stats}")
print(f"Speedup: {seq_stats['mean'] / concurrent_stats['mean']:.2f}x")
```

### Task 5: Optimize Server

Configure server for performance:

```python
# Increase thread pool
server = grpc.server(
    futures.ThreadPoolExecutor(max_workers=100),  # More workers
    maximum_concurrent_rpcs=1000,  # Max concurrent RPCs
    options=[
        ('grpc.keepalive_time_ms', 30000),
        ('grpc.keepalive_timeout_ms', 5000),
        ('grpc.keepalive_permit_without_calls', True),
        ('grpc.http2.max_pings_without_data', 0),
        ('grpc.http2.min_time_between_pings_ms', 10000),
    ]
)
```

### Task 6: Measure Message Sizes

Compare compressed vs uncompressed:

```python
import sys

request = user_pb2.CreateUserRequest(
    email="alice@example.com",
    name="Alice"
)

# Uncompressed size
size_uncompressed = request.SerializeToString().__len__()

# Compressed size (simulate)
import gzip
size_compressed = len(gzip.compress(request.SerializeToString()))

print(f"Uncompressed: {size_uncompressed} bytes")
print(f"Compressed: {size_compressed} bytes")
print(f"Compression ratio: {size_uncompressed / size_compressed:.2f}x")
```

## Expected Output

Benchmark results:

```
Sequential: {'mean': 0.5, 'median': 0.48, 'p95': 0.6, 'p99': 0.65, 'min': 0.4, 'max': 0.7}
Concurrent: {'mean': 0.1, 'median': 0.09, 'p95': 0.15, 'p99': 0.18, 'min': 0.08, 'max': 0.2}
Speedup: 5.00x
```

## Validation

```bash
make lesson-12
```

## Common Pitfalls

1. **Not reusing connections**: Expensive channel creation
2. **Sequential when concurrent possible**: Slower than needed
3. **Too many concurrent requests**: Overwhelms server
4. **No compression for large messages**: Wastes bandwidth
5. **Not measuring**: Can't optimize what you don't measure

### Break Me Exercise

Try this (no connection reuse):

```python
# Creates new connection for each request
for i in range(1000):
    channel = grpc.insecure_channel("localhost:50051")
    stub = UserServiceStub(channel)
    stub.CreateUser(request)
    channel.close()  # Very slow!
```

**What happens?**
- Each request creates new TCP connection
- High latency
- Wastes resources

## Key Takeaways

- **Reuse connections**: Create channel once, use many times
- **Use concurrency**: Parallelize independent requests
- **Enable compression**: For large messages
- **Measure performance**: Benchmark before/after optimizations
- **Configure server**: Tune thread pool, keep-alive

## Congratulations! 🎉

You've completed all 12 lessons! You now understand:

- ✅ Basic gRPC concepts (unary RPC, protos)
- ✅ API design best practices
- ✅ Reliability (deadlines, errors, metadata)
- ✅ Advanced features (streaming, interceptors)
- ✅ Production patterns (reflection, retries, idempotency)
- ✅ Operations (observability, security, performance)

**Next steps:**
- Build your own gRPC services
- Explore advanced topics (load balancing, service mesh)
- Contribute to open-source gRPC projects
- Share your knowledge!
