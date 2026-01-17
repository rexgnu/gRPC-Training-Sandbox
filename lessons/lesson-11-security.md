# Lesson 11: Security

## Objective

Learn how to secure gRPC communications with TLS (Transport Layer Security) and mTLS (mutual TLS) for authentication.

## Concepts

### Why TLS?

**Without TLS:**
- Data transmitted in plaintext
- Vulnerable to man-in-the-middle attacks
- No server authentication

**With TLS:**
- Encrypted communication
- Server authentication (certificate)
- Data integrity

### TLS vs mTLS

**TLS (one-way):**
- Client verifies server certificate
- Server doesn't verify client
- Common for web APIs

**mTLS (mutual):**
- Client verifies server certificate
- Server verifies client certificate
- Both sides authenticated
- Common for service-to-service

### Certificates

**Components:**
- **Private key**: Secret, never shared
- **Certificate**: Public, contains identity
- **CA (Certificate Authority)**: Signs certificates

**Self-signed certs:**
- For development/testing
- Not trusted by default
- Need to configure trust

## Tasks

### Task 1: Generate Self-Signed Certificates

Create script to generate certs:

```bash
#!/bin/bash
# scripts/generate_certs.sh

# Create directory
mkdir -p deploy/certs

# Generate CA private key
openssl genrsa -out deploy/certs/ca-key.pem 4096

# Generate CA certificate
openssl req -new -x509 -days 365 -key deploy/certs/ca-key.pem \
  -out deploy/certs/ca-cert.pem -subj "/CN=grpc-ca"

# Generate server private key
openssl genrsa -out deploy/certs/server-key.pem 4096

# Generate server certificate request
openssl req -new -key deploy/certs/server-key.pem \
  -out deploy/certs/server.csr -subj "/CN=localhost"

# Sign server certificate with CA
openssl x509 -req -days 365 -in deploy/certs/server.csr \
  -CA deploy/certs/ca-cert.pem -CAkey deploy/certs/ca-key.pem \
  -CAcreateserial -out deploy/certs/server-cert.pem

# Generate client private key (for mTLS)
openssl genrsa -out deploy/certs/client-key.pem 4096

# Generate client certificate request
openssl req -new -key deploy/certs/client-key.pem \
  -out deploy/certs/client.csr -subj "/CN=grpc-client"

# Sign client certificate with CA
openssl x509 -req -days 365 -in deploy/certs/client.csr \
  -CA deploy/certs/ca-cert.pem -CAkey deploy/certs/ca-key.pem \
  -CAcreateserial -out deploy/certs/client-cert.pem

echo "Certificates generated in deploy/certs/"
```

Run:
```bash
chmod +x scripts/generate_certs.sh
./scripts/generate_certs.sh
```

### Task 2: Configure Server with TLS

Modify server to use TLS:

```python
import grpc
from concurrent import futures

def serve_tls(port: int = 50051):
    # Read server certificate and key
    with open('deploy/certs/server-cert.pem', 'rb') as f:
        server_cert = f.read()
    with open('deploy/certs/server-key.pem', 'rb') as f:
        server_key = f.read()
    
    # Create server credentials
    server_credentials = grpc.ssl_server_credentials(
        [(server_key, server_cert)]
    )
    
    # Create server with TLS
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    user_pb2_grpc.add_UserServiceServicer_to_server(
        UserServiceServicer(), server
    )
    
    server.add_secure_port(f"[::]:{port}", server_credentials)
    server.start()
    print(f"UserService listening on port {port} with TLS")
    return server
```

### Task 3: Configure Client with TLS

Modify client to use TLS:

```python
import grpc

def create_secure_channel(host: str = "localhost", port: int = 50051):
    # Read CA certificate (for server verification)
    with open('deploy/certs/ca-cert.pem', 'rb') as f:
        ca_cert = f.read()
    
    # Create channel credentials
    credentials = grpc.ssl_channel_credentials(ca_cert)
    
    # Create secure channel
    channel = grpc.secure_channel(f"{host}:{port}", credentials)
    return channel
```

Use in client:

```python
channel = create_secure_channel("localhost", 50051)
stub = user_pb2_grpc.UserServiceStub(channel)
response = stub.CreateUser(request)
```

### Task 4: Configure mTLS (Mutual TLS)

Server side (verify client):

```python
def serve_mtls(port: int = 50051):
    # Read server cert/key
    with open('deploy/certs/server-cert.pem', 'rb') as f:
        server_cert = f.read()
    with open('deploy/certs/server-key.pem', 'rb') as f:
        server_key = f.read()
    
    # Read CA cert (to verify client)
    with open('deploy/certs/ca-cert.pem', 'rb') as f:
        ca_cert = f.read()
    
    # Require client certificate
    def verify_client_callback(context):
        # Verify client certificate
        return True  # In production, verify certificate details
    
    server_credentials = grpc.ssl_server_credentials(
        [(server_key, server_cert)],
        root_certificates=ca_cert,
        require_client_auth=True
    )
    
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    user_pb2_grpc.add_UserServiceServicer_to_server(
        UserServiceServicer(), server
    )
    
    server.add_secure_port(f"[::]:{port}", server_credentials)
    server.start()
    return server
```

Client side (provide client cert):

```python
def create_mtls_channel(host: str = "localhost", port: int = 50051):
    # Read client cert/key
    with open('deploy/certs/client-cert.pem', 'rb') as f:
        client_cert = f.read()
    with open('deploy/certs/client-key.pem', 'rb') as f:
        client_key = f.read()
    
    # Read CA cert (for server verification)
    with open('deploy/certs/ca-cert.pem', 'rb') as f:
        ca_cert = f.read()
    
    # Create credentials with client certificate
    credentials = grpc.ssl_channel_credentials(
        root_certificates=ca_cert,
        private_key=client_key,
        certificate_chain=client_cert
    )
    
    channel = grpc.secure_channel(f"{host}:{port}", credentials)
    return channel
```

### Task 5: Test TLS Connection

```python
# Test TLS connection
channel = create_secure_channel("localhost", 50051)
stub = user_pb2_grpc.UserServiceStub(channel)

try:
    response = stub.CreateUser(user_pb2.CreateUserRequest(
        email="alice@example.com",
        name="Alice"
    ))
    print(f"Success: {response.user.user_id}")
except grpc.RpcError as e:
    print(f"Error: {e.code()} - {e.details()}")
```

### Task 6: Use grpcurl with TLS

```bash
# With TLS
grpcurl -cacert deploy/certs/ca-cert.pem \
  localhost:50051 \
  payments.v1.UserService/CreateUser \
  -d '{"email":"alice@example.com","name":"Alice"}'

# With mTLS
grpcurl -cacert deploy/certs/ca-cert.pem \
  -cert deploy/certs/client-cert.pem \
  -key deploy/certs/client-key.pem \
  localhost:50051 \
  payments.v1.UserService/CreateUser \
  -d '{"email":"alice@example.com","name":"Alice"}'
```

## Expected Output

Server:
```
UserService listening on port 50051 with TLS
```

Client:
```
Success: 550e8400-e29b-41d4-a716-446655440000
```

## Validation

```bash
make lesson-11
```

## Common Pitfalls

1. **Wrong certificate**: Server/client cert mismatch
2. **Not trusting CA**: Client doesn't trust server cert
3. **Expired certificates**: Certs expire after validity period
4. **Missing client cert**: mTLS requires client cert
5. **Insecure fallback**: Don't allow insecure connections in production

### Break Me Exercise

Try connecting without TLS to TLS server:

```python
# Wrong: insecure channel to secure server
channel = grpc.insecure_channel("localhost:50051")
stub = user_pb2_grpc.UserServiceStub(channel)
response = stub.CreateUser(request)  # Fails!
```

**What happens?**
- Connection refused or protocol error
- TLS required, but client using insecure channel

## Key Takeaways

- **TLS**: Encrypts communication, verifies server
- **mTLS**: Also verifies client (mutual authentication)
- Use self-signed certs for development
- Use proper CA-signed certs in production
- Configure both server and client for TLS

## Next Steps

Proceed to [Lesson 12: Performance](lesson-12-performance.md) to learn about connection reuse, concurrency, and optimization.
