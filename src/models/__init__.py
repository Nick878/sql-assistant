"""Models package for SQL Assistant."""
from .schemas import (
    TableInfo,
    ColumnInfo,
    ForeignKeyInfo,
    IndexInfo,
    DatabaseSchema,
    QueryRequest,
    SQLQuery,
    QueryResult,
    PerformanceMetrics,
    ExampleQuery,
)

__all__ = [
    "TableInfo",
    "ColumnInfo",
    "ForeignKeyInfo",
    "IndexInfo",
    "DatabaseSchema",
    "QueryRequest",
    "SQLQuery",
    "QueryResult",
    "PerformanceMetrics",
    "ExampleQuery",
]
