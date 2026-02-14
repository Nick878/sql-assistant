"""
Pydantic models for type-safe data structures.
"""
from typing import Optional, List, Dict, Any
from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict


class TableInfo(BaseModel):
    """Database table metadata."""
    model_config = ConfigDict(frozen=True)
    
    name: str
    schema: str = "public"
    columns: List["ColumnInfo"]
    primary_key: Optional[List[str]] = None
    foreign_keys: List["ForeignKeyInfo"] = Field(default_factory=list)
    indexes: List["IndexInfo"] = Field(default_factory=list)


class ColumnInfo(BaseModel):
    """Database column metadata."""
    model_config = ConfigDict(frozen=True)
    
    name: str
    data_type: str
    is_nullable: bool
    default_value: Optional[str] = None
    description: Optional[str] = None


class ForeignKeyInfo(BaseModel):
    """Foreign key relationship metadata."""
    model_config = ConfigDict(frozen=True)
    
    column: str
    referenced_table: str
    referenced_column: str


class IndexInfo(BaseModel):
    """Database index metadata."""
    model_config = ConfigDict(frozen=True)
    
    name: str
    columns: List[str]
    is_unique: bool
    index_type: str = "btree"


class DatabaseSchema(BaseModel):
    """Complete database schema."""
    
    tables: Dict[str, TableInfo]
    
    def get_table(self, table_name: str) -> Optional[TableInfo]:
        """Get table info by name."""
        return self.tables.get(table_name)
    
    def to_markdown(self) -> str:
        """Convert schema to markdown documentation."""
        lines = ["# Database Schema\n"]
        
        for table_name, table in self.tables.items():
            lines.append(f"## {table_name}\n")
            lines.append("| Column | Type | Nullable | Description |")
            lines.append("|--------|------|----------|-------------|")
            
            for col in table.columns:
                nullable = "Yes" if col.is_nullable else "No"
                desc = col.description or ""
                lines.append(f"| {col.name} | {col.data_type} | {nullable} | {desc} |")
            
            if table.foreign_keys:
                lines.append("\n**Foreign Keys:**")
                for fk in table.foreign_keys:
                    lines.append(f"- `{fk.column}` → `{fk.referenced_table}.{fk.referenced_column}`")
            
            lines.append("")
        
        return "\n".join(lines)


class QueryRequest(BaseModel):
    """User's natural language query request."""
    
    question: str = Field(..., min_length=1, max_length=500)
    context: Optional[Dict[str, Any]] = None
    explain: bool = True
    execute: bool = False


class SQLQuery(BaseModel):
    """Generated SQL query with metadata."""
    
    sql: str
    explanation: str
    confidence: float = Field(ge=0.0, le=1.0)
    tables_used: List[str] = Field(default_factory=list)
    query_type: str  # SELECT, INSERT, UPDATE, DELETE, etc.
    is_safe: bool = True
    safety_warnings: List[str] = Field(default_factory=list)


class QueryResult(BaseModel):
    """Query execution result."""
    
    query: SQLQuery
    rows: List[Dict[str, Any]] = Field(default_factory=list)
    row_count: int
    execution_time_ms: float
    columns: List[str] = Field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for display."""
        return {
            "sql": self.query.sql,
            "explanation": self.query.explanation,
            "row_count": self.row_count,
            "execution_time_ms": self.execution_time_ms,
            "rows": self.rows[:10],  # Limit for display
        }


class PerformanceMetrics(BaseModel):
    """Query performance analysis."""
    
    query_id: str
    execution_time_ms: float
    rows_examined: int
    rows_returned: int
    cost_estimate: float
    missing_indexes: List[str] = Field(default_factory=list)
    bottlenecks: List[str] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=datetime.utcnow)


class ExampleQuery(BaseModel):
    """Stored example query for RAG."""
    
    question: str
    sql: str
    tables_used: List[str]
    explanation: str
    performance_metrics: Optional[PerformanceMetrics] = None
    tags: List[str] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=datetime.utcnow)
