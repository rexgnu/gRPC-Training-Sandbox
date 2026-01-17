#!/bin/bash
# Wait for gRPC services to be ready

set -e

SERVICES=(
    "localhost:50051"  # UserService
    "localhost:50052"  # WalletService
    "localhost:50053"  # FxService
    "localhost:50054"  # PaymentService
)

TIMEOUT=30
ELAPSED=0

echo "Waiting for gRPC services to be ready..."

for service in "${SERVICES[@]}"; do
    host=$(echo $service | cut -d: -f1)
    port=$(echo $service | cut -d: -f2)
    
    echo -n "Checking $service... "
    
    while [ $ELAPSED -lt $TIMEOUT ]; do
        if nc -z "$host" "$port" 2>/dev/null; then
            echo "ready"
            break
        fi
        sleep 1
        ELAPSED=$((ELAPSED + 1))
    done
    
    if [ $ELAPSED -ge $TIMEOUT ]; then
        echo "timeout"
        exit 1
    fi
    
    ELAPSED=0
done

echo "All services are ready!"
