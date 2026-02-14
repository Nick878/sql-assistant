"""
Database connection management with connection pooling.
"""
import logging
from typing import Optional, Any
from contextlib import contextmanager
import sqlalchemy as sa
from sqlalchemy.engine import Engine
from sqlalchemy.pool import QueuePool

logger = logging.getLogger(__name__)


class DatabaseConnection:
    """Manages database connections with pooling."""
    
    def __init__(
        self,
        database_url: str,
        pool_size: int = 5,
        max_overflow: int = 10,
        pool_timeout: int = 30,
    ):
        """
        Initialize database connection.
        
        Args:
            database_url: SQLAlchemy connection string
            pool_size: Number of connections to maintain
            max_overflow: Max connections beyond pool_size
            pool_timeout: Seconds to wait for connection
        """
        self.database_url = database_url
        self._engine: Optional[Engine] = None
        self.pool_size = pool_size
        self.max_overflow = max_overflow
        self.pool_timeout = pool_timeout
    
    @property
    def engine(self) -> Engine:
        """Lazy initialization of database engine."""
        if self._engine is None:
            self._engine = sa.create_engine(
                self.database_url,
                poolclass=QueuePool,
                pool_size=self.pool_size,
                max_overflow=self.max_overflow,
                pool_timeout=self.pool_timeout,
                echo=False,  # Set to True for SQL logging
            )
            logger.info(f"Database engine created: {self.database_url.split('@')[-1]}")
        return self._engine
    
    @contextmanager
    def get_connection(self):
        """
        Context manager for database connections.
        
        Usage:
            with db.get_connection() as conn:
                result = conn.execute(query)
        """
        conn = self.engine.connect()
        try:
            yield conn
        except Exception as e:
            logger.error(f"Database error: {e}")
            raise
        finally:
            conn.close()
    
    def execute(self, query: str, params: Optional[dict] = None) -> Any:
        """
        Execute a query and return results.
        
        Args:
            query: SQL query string
            params: Optional query parameters
            
        Returns:
            Query result
        """
        with self.get_connection() as conn:
            result = conn.execute(sa.text(query), params or {})
            return result
    
    def fetch_all(self, query: str, params: Optional[dict] = None) -> list[dict]:
        """
        Execute query and fetch all results as dictionaries.
        
        Args:
            query: SQL query string
            params: Optional query parameters
            
        Returns:
            List of row dictionaries
        """
        with self.get_connection() as conn:
            result = conn.execute(sa.text(query), params or {})
            columns = result.keys()
            return [dict(zip(columns, row)) for row in result.fetchall()]
    
    def fetch_one(self, query: str, params: Optional[dict] = None) -> Optional[dict]:
        """
        Execute query and fetch one result as dictionary.
        
        Args:
            query: SQL query string
            params: Optional query parameters
            
        Returns:
            Row dictionary or None
        """
        with self.get_connection() as conn:
            result = conn.execute(sa.text(query), params or {})
            row = result.fetchone()
            if row:
                columns = result.keys()
                return dict(zip(columns, row))
            return None
    
    def test_connection(self) -> bool:
        """
        Test database connection.
        
        Returns:
            True if connection successful, False otherwise
        """
        try:
            with self.get_connection() as conn:
                conn.execute(sa.text("SELECT 1"))
            logger.info("Database connection test successful")
            return True
        except Exception as e:
            logger.error(f"Database connection test failed: {e}")
            return False
    
    def close(self):
        """Close database engine and cleanup connections."""
        if self._engine:
            self._engine.dispose()
            logger.info("Database engine disposed")
            self._engine = None
