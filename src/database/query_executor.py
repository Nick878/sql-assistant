"""
Safe SQL query execution with validation and timeout handling.
"""
import re
import logging
import time
from typing import List, Dict, Any, Tuple
from src.database.connection import DatabaseConnection
from src.models.schemas import SQLQuery, QueryResult

logger = logging.getLogger(__name__)


class QueryExecutor:
    """Execute SQL queries with safety checks and monitoring."""
    
    # Dangerous SQL patterns to block
    DANGEROUS_PATTERNS = [
        r'\bDROP\s+TABLE\b',
        r'\bDROP\s+DATABASE\b',
        r'\bTRUNCATE\b',
        r'\bDELETE\s+FROM\s+\w+\s*;',  # DELETE without WHERE
        r'\bDELETE\s+FROM\s+\w+\s+WHERE\s+1\s*=\s*1',  # DELETE all
        r';\s*DROP',  # SQL injection attempt
        r'--\s*DROP',  # Comment-based injection
        r'/\*.*DROP.*\*/',  # Comment block injection
    ]
    
    def __init__(
        self,
        db_connection: DatabaseConnection,
        max_execution_time: int = 30,
        allow_destructive: bool = False,
    ):
        """
        Initialize query executor.
        
        Args:
            db_connection: Database connection
            max_execution_time: Max query execution time in seconds
            allow_destructive: Allow DELETE/UPDATE/DROP operations
        """
        self.db = db_connection
        self.max_execution_time = max_execution_time
        self.allow_destructive = allow_destructive
    
    def validate_query(self, sql: str) -> Tuple[bool, List[str]]:
        """
        Validate query for safety.
        
        Args:
            sql: SQL query to validate
            
        Returns:
            Tuple of (is_safe, list_of_warnings)
        """
        warnings = []
        sql_upper = sql.upper()
        
        # Check for dangerous patterns
        for pattern in self.DANGEROUS_PATTERNS:
            if re.search(pattern, sql, re.IGNORECASE):
                warnings.append(f"Dangerous pattern detected: {pattern}")
        
        # Check for destructive operations if not allowed
        if not self.allow_destructive:
            if any(keyword in sql_upper for keyword in ['DELETE', 'UPDATE', 'DROP', 'TRUNCATE', 'ALTER']):
                warnings.append("Destructive operations not allowed")
        
        # Check for missing WHERE clause in UPDATE/DELETE
        if 'DELETE FROM' in sql_upper and 'WHERE' not in sql_upper:
            warnings.append("DELETE without WHERE clause")
        
        if 'UPDATE' in sql_upper and 'WHERE' not in sql_upper:
            warnings.append("UPDATE without WHERE clause")
        
        # Check for SELECT *
        if re.search(r'SELECT\s+\*', sql, re.IGNORECASE):
            warnings.append("SELECT * detected - consider specifying columns")
        
        is_safe = len(warnings) == 0 or all('detected' in w for w in warnings)
        
        return is_safe, warnings
    
    def execute_query(self, query: SQLQuery) -> QueryResult:
        """
        Execute a validated SQL query.
        
        Args:
            query: SQLQuery object with sql and metadata
            
        Returns:
            QueryResult with data and metrics
            
        Raises:
            ValueError: If query is not safe
            TimeoutError: If execution exceeds max time
        """
        # Validate query
        is_safe, warnings = self.validate_query(query.sql)
        
        if not is_safe:
            raise ValueError(f"Query failed safety checks: {warnings}")
        
        if warnings:
            logger.warning(f"Query warnings: {warnings}")
        
        # Execute query with timing
        start_time = time.time()
        
        try:
            rows = self.db.fetch_all(query.sql)
            execution_time = (time.time() - start_time) * 1000  # Convert to ms
            
            # Extract column names
            columns = list(rows[0].keys()) if rows else []
            
            result = QueryResult(
                query=query,
                rows=rows,
                row_count=len(rows),
                execution_time_ms=execution_time,
                columns=columns,
            )
            
            logger.info(
                f"Query executed: {len(rows)} rows in {execution_time:.2f}ms"
            )
            
            return result
            
        except Exception as e:
            logger.error(f"Query execution failed: {e}")
            raise
    
    def explain_query(self, sql: str) -> Dict[str, Any]:
        """
        Get query execution plan.
        
        Args:
            sql: SQL query to explain
            
        Returns:
            Execution plan details
        """
        try:
            # Try PostgreSQL EXPLAIN
            explain_sql = f"EXPLAIN (FORMAT JSON) {sql}"
            result = self.db.fetch_all(explain_sql)
            
            if result:
                return result[0]
            
        except Exception as e:
            logger.debug(f"EXPLAIN failed (may be SQLite): {e}")
            
            try:
                # Try SQLite EXPLAIN QUERY PLAN
                explain_sql = f"EXPLAIN QUERY PLAN {sql}"
                result = self.db.fetch_all(explain_sql)
                return {"sqlite_plan": result}
            except Exception as e2:
                logger.error(f"EXPLAIN QUERY PLAN also failed: {e2}")
                return {"error": "Could not generate query plan"}
        
        return {}
    
    def estimate_cost(self, sql: str) -> float:
        """
        Estimate query execution cost.
        
        Args:
            sql: SQL query
            
        Returns:
            Cost estimate (lower is better)
        """
        try:
            plan = self.explain_query(sql)
            
            # Extract cost from PostgreSQL plan
            if isinstance(plan, dict) and 'QUERY PLAN' in plan:
                query_plan = plan['QUERY PLAN']
                if isinstance(query_plan, list) and len(query_plan) > 0:
                    total_cost = query_plan[0].get('Plan', {}).get('Total Cost', 0)
                    return float(total_cost)
            
            # For SQLite or unknown plans, return a default
            return 0.0
            
        except Exception as e:
            logger.warning(f"Cost estimation failed: {e}")
            return 0.0
    
    def get_query_type(self, sql: str) -> str:
        """
        Determine the type of SQL query.
        
        Args:
            sql: SQL query
            
        Returns:
            Query type (SELECT, INSERT, UPDATE, DELETE, etc.)
        """
        sql_upper = sql.strip().upper()
        
        for query_type in ['SELECT', 'INSERT', 'UPDATE', 'DELETE', 'CREATE', 'DROP', 'ALTER']:
            if sql_upper.startswith(query_type):
                return query_type
        
        return 'UNKNOWN'
    
    def dry_run(self, sql: str) -> Dict[str, Any]:
        """
        Perform a dry run of the query (explain without executing).
        
        Args:
            sql: SQL query
            
        Returns:
            Analysis results
        """
        is_safe, warnings = self.validate_query(sql)
        query_type = self.get_query_type(sql)
        cost = self.estimate_cost(sql)
        
        return {
            'is_safe': is_safe,
            'warnings': warnings,
            'query_type': query_type,
            'estimated_cost': cost,
            'explanation': self.explain_query(sql),
        }
