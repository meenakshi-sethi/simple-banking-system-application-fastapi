#!/bin/bash

# Banking System Setup Script
# This script sets up the entire environment with one command

set -e

echo "=========================================="
echo "Banking System Setup"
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

# Step 1: Check if Docker is installed
echo ""
echo "Step 1: Checking Docker installation..."
if ! command -v docker &> /dev/null; then
    print_error "Docker is not installed. Please install Docker first."
    exit 1
fi
print_status "Docker is installed"

# Step 2: Check if Docker is running
echo ""
echo "Step 2: Checking if Docker is running..."
if ! docker info &> /dev/null; then
    print_error "Docker is not running. Please start Docker first."
    exit 1
fi
print_status "Docker is running"

# Step 3: Check if docker-compose is available
echo ""
echo "Step 3: Checking docker-compose..."
if command -v docker-compose &> /dev/null; then
    COMPOSE_CMD="docker-compose"
elif docker compose version &> /dev/null; then
    COMPOSE_CMD="docker compose"
else
    print_error "docker-compose is not available. Please install it first."
    exit 1
fi
print_status "docker-compose is available (using: $COMPOSE_CMD)"


# Step 4: Check if PostgreSQL container already exists
echo ""
echo "Step 4: Checking for existing PostgreSQL container..."
if docker ps -a --format '{{.Names}}' | grep -q "^banking_postgres$"; then
    if docker ps --format '{{.Names}}' | grep -q "^banking_postgres$"; then
        print_warning "PostgreSQL container is already running"
    else
        print_warning "PostgreSQL container exists but is stopped. Starting it..."
        docker start banking_postgres
    fi
else
    print_status "No existing container found. Will create a new one."
fi

# Step 5: Start PostgreSQL container with docker-compose
echo ""
echo "Step 5: Starting PostgreSQL container..."
$COMPOSE_CMD up -d
print_status "PostgreSQL container started"

# Step 6: Wait for database to be ready
echo ""
echo "Step 6: Waiting for database to be ready..."
MAX_RETRIES=30
RETRY_COUNT=0

while [ $RETRY_COUNT -lt $MAX_RETRIES ]; do
    if docker exec banking_postgres pg_isready -U postgres -d banking -p 5432 &> /dev/null; then
        print_status "Database is ready"
        break
    fi
    RETRY_COUNT=$((RETRY_COUNT + 1))
    echo "  Waiting for database... (attempt $RETRY_COUNT/$MAX_RETRIES)"
    sleep 2
done

if [ $RETRY_COUNT -eq $MAX_RETRIES ]; then
    print_error "Database failed to become ready after $MAX_RETRIES attempts"
    exit 1
fi

# Step 7: Run DDL script to create tables
echo ""
echo "Step 7: Running DDL script to create tables..."
docker exec -i banking_postgres psql -U postgres -d banking < data/ddl.sql
print_status "Database schema created"

# Step 8: Run DML script to seed data
echo ""
echo "Step 8: Running DML script to seed sample data..."
docker exec -i banking_postgres psql -U postgres -d banking < data/dml.sql
print_status "Sample data inserted"

# Step 9: Start FastAPI application
echo ""
echo "Step 9: Starting FastAPI application..."
echo ""
print_status "Setup complete!"
echo ""
echo "=========================================="
echo "Starting the FastAPI server..."
echo "Access the application at: http://localhost:8000"
echo "API documentation at: http://localhost:8000/docs"
echo "Press Ctrl+C to stop the server"
echo "=========================================="
echo ""

# Activate virtual environment if it exists
if [ -d ".venv" ]; then
    source .venv/bin/activate
fi

# Start the FastAPI application
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
