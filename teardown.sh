#!/bin/bash

# Banking System Teardown Script
# This script stops the application and removes the PostgreSQL container

set -e

echo "=========================================="
echo "Banking System Teardown"
echo "=========================================="

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to print colored messages
print_status() {
    echo -e "${GREEN}[✓]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[!]${NC} $1"
}

print_error() {
    echo -e "${RED}[✗]${NC} $1"
}

# Determine docker-compose command
if command -v docker-compose &> /dev/null; then
    COMPOSE_CMD="docker-compose"
elif docker compose version &> /dev/null; then
    COMPOSE_CMD="docker compose"
else
    print_error "docker-compose is not available."
    exit 1
fi

# Step 1: Stop FastAPI application (if running via process)
echo ""
echo "Step 1: Stopping FastAPI application..."
if pgrep -f "uvicorn app.main:app" > /dev/null; then
    pkill -f "uvicorn app.main:app" || true
    print_status "FastAPI application stopped"
else
    print_warning "FastAPI application is not running"
fi

# Step 2: Stop and remove PostgreSQL container
echo ""
echo "Step 2: Stopping and removing PostgreSQL container..."
if docker ps -a --format '{{.Names}}' | grep -q "^banking_postgres$"; then
    $COMPOSE_CMD down
    print_status "PostgreSQL container stopped and removed"
else
    print_warning "PostgreSQL container does not exist"
fi

# Step 3: Optionally remove the data volume
echo ""
echo "Step 3: Checking for data volume..."
if docker volume ls --format '{{.Name}}' | grep -q "postgres_data"; then
    read -p "Do you want to remove the data volume? This will delete all data. (y/N): " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        $COMPOSE_CMD down -v
        print_status "Data volume removed"
    else
        print_warning "Data volume preserved"
    fi
fi

echo ""
print_status "Teardown complete!"
echo "=========================================="
