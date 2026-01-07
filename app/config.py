"""
Database configuration settings for the Banking System.
"""
import os

# Database connection settings
DATABASE_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "port": int(os.getenv("DB_PORT", "5492")),
    "database": os.getenv("DB_NAME", "banking"),
    "user": os.getenv("DB_USER", "postgres"),
    "password": os.getenv("DB_PASSWORD", "postgres"),
}

# Connection string for psycopg2
def get_connection_string() -> str:
    """Returns the PostgreSQL connection string."""
    return (
        f"host={DATABASE_CONFIG['host']} "
        f"port={DATABASE_CONFIG['port']} "
        f"dbname={DATABASE_CONFIG['database']} "
        f"user={DATABASE_CONFIG['user']} "
        f"password={DATABASE_CONFIG['password']}"
    )

# DSN format for connection pooling
def get_dsn() -> str:
    """Returns the PostgreSQL DSN for connection pooling."""
    return (
        f"postgresql://{DATABASE_CONFIG['user']}:{DATABASE_CONFIG['password']}"
        f"@{DATABASE_CONFIG['host']}:{DATABASE_CONFIG['port']}"
        f"/{DATABASE_CONFIG['database']}"
    )
