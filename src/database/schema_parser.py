"""
Database schema introspection and parsing.
"""
import logging
from typing import List, Dict
from src.database.connection import DatabaseConnection
from src.models.schemas import (
    DatabaseSchema,
    TableInfo,
    ColumnInfo,
    ForeignKeyInfo,
    IndexInfo,
)

logger = logging.getLogger(__name__)


class SchemaParser:
    """Extract and parse database schema metadata."""
    
    def __init__(self, db_connection: DatabaseConnection):
        """
        Initialize schema parser.
        
        Args:
            db_connection: Database connection instance
        """
        self.db = db_connection
        self._cached_schema: DatabaseSchema | None = None
    
    def parse_schema(self, refresh: bool = False) -> DatabaseSchema:
        """
        Parse complete database schema.
        
        Args:
            refresh: Force refresh of cached schema
            
        Returns:
            Complete database schema
        """
        if self._cached_schema and not refresh:
            return self._cached_schema
        
        logger.info("Parsing database schema...")
        
        tables = {}
        table_names = self._get_table_names()
        
        for table_name in table_names:
            logger.debug(f"Parsing table: {table_name}")
            tables[table_name] = self._parse_table(table_name)
        
        self._cached_schema = DatabaseSchema(tables=tables)
        logger.info(f"Parsed {len(tables)} tables")
        
        return self._cached_schema
    
    def _get_table_names(self) -> List[str]:
        """Get all table names in the database."""
        # PostgreSQL query
        query = """
            SELECT table_name 
            FROM information_schema.tables 
            WHERE table_schema = 'public' 
            AND table_type = 'BASE TABLE'
            ORDER BY table_name
        """
        
        try:
            results = self.db.fetch_all(query)
            return [row['table_name'] for row in results]
        except Exception as e:
            # Fallback for SQLite
            logger.debug(f"PostgreSQL query failed, trying SQLite: {e}")
            query = """
                SELECT name as table_name 
                FROM sqlite_master 
                WHERE type='table' 
                AND name NOT LIKE 'sqlite_%'
                ORDER BY name
            """
            results = self.db.fetch_all(query)
            return [row['table_name'] for row in results]
    
    def _parse_table(self, table_name: str) -> TableInfo:
        """Parse metadata for a single table."""
        columns = self._get_columns(table_name)
        foreign_keys = self._get_foreign_keys(table_name)
        indexes = self._get_indexes(table_name)
        primary_key = self._get_primary_key(table_name)
        
        return TableInfo(
            name=table_name,
            schema="public",
            columns=columns,
            primary_key=primary_key,
            foreign_keys=foreign_keys,
            indexes=indexes,
        )
    
    def _get_columns(self, table_name: str) -> List[ColumnInfo]:
        """Get column information for a table."""
        # PostgreSQL query
        query = """
            SELECT 
                column_name,
                data_type,
                is_nullable,
                column_default
            FROM information_schema.columns
            WHERE table_name = :table_name
            AND table_schema = 'public'
            ORDER BY ordinal_position
        """
        
        try:
            results = self.db.fetch_all(query, {"table_name": table_name})
        except Exception:
            # SQLite fallback
            query = f"PRAGMA table_info({table_name})"
            results = self.db.fetch_all(query)
            # Transform SQLite results to match PostgreSQL format
            results = [
                {
                    'column_name': row['name'],
                    'data_type': row['type'],
                    'is_nullable': 'YES' if row['notnull'] == 0 else 'NO',
                    'column_default': row['dflt_value']
                }
                for row in results
            ]
        
        return [
            ColumnInfo(
                name=row['column_name'],
                data_type=row['data_type'],
                is_nullable=row['is_nullable'] == 'YES',
                default_value=row['column_default'],
            )
            for row in results
        ]
    
    def _get_foreign_keys(self, table_name: str) -> List[ForeignKeyInfo]:
        """Get foreign key constraints for a table."""
        # PostgreSQL query
        query = """
            SELECT
                kcu.column_name,
                ccu.table_name AS referenced_table,
                ccu.column_name AS referenced_column
            FROM information_schema.table_constraints AS tc
            JOIN information_schema.key_column_usage AS kcu
                ON tc.constraint_name = kcu.constraint_name
                AND tc.table_schema = kcu.table_schema
            JOIN information_schema.constraint_column_usage AS ccu
                ON ccu.constraint_name = tc.constraint_name
                AND ccu.table_schema = tc.table_schema
            WHERE tc.constraint_type = 'FOREIGN KEY'
                AND tc.table_name = :table_name
                AND tc.table_schema = 'public'
        """
        
        try:
            results = self.db.fetch_all(query, {"table_name": table_name})
        except Exception:
            # SQLite fallback
            query = f"PRAGMA foreign_key_list({table_name})"
            results = self.db.fetch_all(query)
            results = [
                {
                    'column_name': row['from'],
                    'referenced_table': row['table'],
                    'referenced_column': row['to']
                }
                for row in results
            ]
        
        return [
            ForeignKeyInfo(
                column=row['column_name'],
                referenced_table=row['referenced_table'],
                referenced_column=row['referenced_column'],
            )
            for row in results
        ]
    
    def _get_indexes(self, table_name: str) -> List[IndexInfo]:
        """Get index information for a table."""
        # PostgreSQL query
        query = """
            SELECT
                i.relname as index_name,
                array_agg(a.attname ORDER BY a.attnum) as columns,
                ix.indisunique as is_unique
            FROM pg_class t
            JOIN pg_index ix ON t.oid = ix.indrelid
            JOIN pg_class i ON i.oid = ix.indexrelid
            JOIN pg_attribute a ON a.attrelid = t.oid AND a.attnum = ANY(ix.indkey)
            WHERE t.relname = :table_name
                AND t.relkind = 'r'
            GROUP BY i.relname, ix.indisunique
        """
        
        try:
            results = self.db.fetch_all(query, {"table_name": table_name})
            return [
                IndexInfo(
                    name=row['index_name'],
                    columns=row['columns'],
                    is_unique=row['is_unique'],
                )
                for row in results
            ]
        except Exception:
            # SQLite: index introspection is more limited
            return []
    
    def _get_primary_key(self, table_name: str) -> List[str] | None:
        """Get primary key columns for a table."""
        # PostgreSQL query
        query = """
            SELECT a.attname
            FROM pg_index i
            JOIN pg_attribute a ON a.attrelid = i.indrelid AND a.attnum = ANY(i.indkey)
            WHERE i.indrelid = :table_name::regclass
                AND i.indisprimary
        """
        
        try:
            results = self.db.fetch_all(query, {"table_name": table_name})
            if results:
                return [row['attname'] for row in results]
        except Exception:
            # SQLite fallback
            query = f"PRAGMA table_info({table_name})"
            results = self.db.fetch_all(query)
            pk_cols = [row['name'] for row in results if row['pk'] > 0]
            if pk_cols:
                return pk_cols
        
        return None
    
    def get_schema_description(self) -> str:
        """
        Generate human-readable schema description for LLM.
        
        Returns:
            Formatted schema description
        """
        schema = self.parse_schema()
        return schema.to_markdown()
    
    def get_relevant_tables(self, question: str) -> List[str]:
        """
        Identify tables likely relevant to a question.
        
        Args:
            question: Natural language question
            
        Returns:
            List of potentially relevant table names
        """
        schema = self.parse_schema()
        question_lower = question.lower()
        
        relevant_tables = []
        
        for table_name, table_info in schema.tables.items():
            # Check if table name appears in question
            if table_name.lower() in question_lower:
                relevant_tables.append(table_name)
                continue
            
            # Check if any column names appear
            for column in table_info.columns:
                if column.name.lower() in question_lower:
                    relevant_tables.append(table_name)
                    break
        
        # If no matches, return all tables (let LLM decide)
        if not relevant_tables:
            relevant_tables = list(schema.tables.keys())
        
        return relevant_tables
