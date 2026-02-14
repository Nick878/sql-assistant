#!/usr/bin/env python3
"""
Initialize sample database for SQL Assistant.
"""
import os
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.database.connection import DatabaseConnection
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def init_database(db_url: str):
    """Initialize database with sample schema and data."""
    
    logger.info("Initializing database...")
    
    # Create connection
    db = DatabaseConnection(db_url)
    
    # Test connection
    if not db.test_connection():
        logger.error("Failed to connect to database")
        return False
    
    # Read schema file
    schema_file = Path(__file__).parent.parent / "data" / "sample_schema.sql"
    
    if not schema_file.exists():
        logger.error(f"Schema file not found: {schema_file}")
        return False
    
    logger.info(f"Reading schema from: {schema_file}")
    schema_sql = schema_file.read_text()
    
    # Split into individual statements
    statements = [s.strip() for s in schema_sql.split(';') if s.strip()]
    
    logger.info(f"Executing {len(statements)} SQL statements...")
    
    # Execute each statement
    for i, statement in enumerate(statements, 1):
        if statement.upper().startswith(('CREATE', 'INSERT', 'ALTER')):
            try:
                db.execute(statement)
                logger.debug(f"Statement {i}/{len(statements)} executed successfully")
            except Exception as e:
                # Some statements might fail if tables already exist
                logger.debug(f"Statement {i} error (may be expected): {e}")
    
    logger.info("Database initialization complete!")
    
    # Verify by counting records
    try:
        customers = db.fetch_one("SELECT COUNT(*) as count FROM customers")
        products = db.fetch_one("SELECT COUNT(*) as count FROM products")
        orders = db.fetch_one("SELECT COUNT(*) as count FROM orders")
        
        logger.info(f"Database contains:")
        logger.info(f"  - {customers['count']} customers")
        logger.info(f"  - {products['count']} products")
        logger.info(f"  - {orders['count']} orders")
        
    except Exception as e:
        logger.warning(f"Could not verify database contents: {e}")
    
    db.close()
    return True


if __name__ == "__main__":
    # Get database URL from environment or use SQLite default
    db_url = os.getenv("DATABASE_URL", "sqlite:///data/sql_assistant.db")
    
    logger.info(f"Database URL: {db_url}")
    
    if init_database(db_url):
        logger.info("✅ Database ready to use!")
        logger.info("You can now run: python -m src.main \"your question\"")
    else:
        logger.error("❌ Database initialization failed")
        sys.exit(1)
