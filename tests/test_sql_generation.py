"""
Tests for SQL generation functionality.
"""
import pytest
from src.llm.client import SQLGenerator
from src.models.schemas import SQLQuery


# Sample test cases covering common query patterns
TEST_CASES = [
    {
        "name": "simple_select",
        "question": "Show all customers",
        "expected_patterns": ["SELECT", "FROM customers"],
        "should_not_contain": ["DELETE", "DROP"],
    },
    {
        "name": "aggregation",
        "question": "Count total number of orders",
        "expected_patterns": ["COUNT", "orders"],
        "should_not_contain": ["SELECT *"],
    },
    {
        "name": "join_query",
        "question": "List all orders with customer names",
        "expected_patterns": ["JOIN", "customers", "orders"],
        "should_not_contain": ["CROSS JOIN"],
    },
    {
        "name": "filtering",
        "question": "Find customers in New York",
        "expected_patterns": ["WHERE", "city"],
        "should_not_contain": [],
    },
    {
        "name": "sorting",
        "question": "List products ordered by price descending",
        "expected_patterns": ["ORDER BY", "price", "DESC"],
        "should_not_contain": [],
    },
    {
        "name": "limit",
        "question": "Show top 10 most expensive products",
        "expected_patterns": ["LIMIT", "ORDER BY", "price"],
        "should_not_contain": [],
    },
    {
        "name": "group_by",
        "question": "Total revenue by product category",
        "expected_patterns": ["GROUP BY", "SUM", "category"],
        "should_not_contain": [],
    },
    {
        "name": "subquery",
        "question": "Find customers who have placed more than 3 orders",
        "expected_patterns": ["HAVING", "COUNT"],
        "should_not_contain": [],
    },
    {
        "name": "date_filtering",
        "question": "Orders placed in the last 30 days",
        "expected_patterns": ["WHERE", "order_date"],
        "should_not_contain": [],
    },
    {
        "name": "complex_join",
        "question": "Show customer names with their total spending",
        "expected_patterns": ["JOIN", "SUM", "GROUP BY"],
        "should_not_contain": [],
    },
]


@pytest.fixture
def sample_schema():
    """Sample database schema for testing."""
    return """
    # Database Schema
    
    ## customers
    | Column | Type | Nullable | Description |
    |--------|------|----------|-------------|
    | customer_id | integer | No | Primary key |
    | email | varchar | No | |
    | first_name | varchar | No | |
    | last_name | varchar | No | |
    | city | varchar | Yes | |
    | country | varchar | Yes | |
    | created_at | timestamp | Yes | |
    
    ## products
    | Column | Type | Nullable | Description |
    |--------|------|----------|-------------|
    | product_id | integer | No | Primary key |
    | name | varchar | No | |
    | category | varchar | No | |
    | price | decimal | No | |
    | stock_quantity | integer | No | |
    
    ## orders
    | Column | Type | Nullable | Description |
    |--------|------|----------|-------------|
    | order_id | integer | No | Primary key |
    | customer_id | integer | No | Foreign key to customers |
    | order_date | timestamp | Yes | |
    | total_amount | decimal | No | |
    | status | varchar | No | |
    """


class TestSQLGeneration:
    """Test SQL query generation."""
    
    @pytest.mark.parametrize("test_case", TEST_CASES, ids=[tc["name"] for tc in TEST_CASES])
    def test_query_generation_patterns(self, test_case, sample_schema):
        """Test that generated queries contain expected patterns."""
        # Note: This test requires ANTHROPIC_API_KEY to be set
        # Skip if not available
        pytest.skip("Requires API key - use for integration testing")
        
        generator = SQLGenerator(api_key="test_key")
        result = generator.generate_query(
            question=test_case["question"],
            schema=sample_schema,
        )
        
        sql_upper = result.sql.upper()
        
        # Check expected patterns are present
        for pattern in test_case["expected_patterns"]:
            assert pattern.upper() in sql_upper, f"Expected pattern '{pattern}' not found in SQL"
        
        # Check forbidden patterns are absent
        for pattern in test_case["should_not_contain"]:
            assert pattern.upper() not in sql_upper, f"Forbidden pattern '{pattern}' found in SQL"
    
    def test_query_structure(self, sample_schema):
        """Test that generated queries have proper structure."""
        pytest.skip("Requires API key - use for integration testing")
        
        generator = SQLGenerator(api_key="test_key")
        result = generator.generate_query(
            question="Show all customers",
            schema=sample_schema,
        )
        
        # Check SQLQuery fields
        assert isinstance(result, SQLQuery)
        assert result.sql
        assert result.explanation
        assert 0 <= result.confidence <= 1
        assert isinstance(result.tables_used, list)
    
    def test_json_response_parsing(self):
        """Test parsing of various JSON response formats."""
        generator = SQLGenerator(api_key="test_key")
        
        # Test normal JSON
        response = '{"sql": "SELECT * FROM test", "explanation": "Test query", "confidence": 0.9, "tables_used": ["test"]}'
        result = generator._parse_response(response)
        assert result["sql"] == "SELECT * FROM test"
        
        # Test JSON in code blocks
        response = '```json\n{"sql": "SELECT * FROM test", "explanation": "Test query"}\n```'
        result = generator._parse_response(response)
        assert result["sql"] == "SELECT * FROM test"
        
        # Test SQL in code blocks (fallback)
        response = '```sql\nSELECT * FROM test\n```'
        result = generator._parse_response(response)
        assert result["sql"] == "SELECT * FROM test"


class TestQueryTypeInference:
    """Test query type inference."""
    
    def test_select_query(self):
        """Test SELECT query type detection."""
        generator = SQLGenerator(api_key="test_key")
        assert generator._infer_query_type("SELECT * FROM users") == "SELECT"
    
    def test_insert_query(self):
        """Test INSERT query type detection."""
        generator = SQLGenerator(api_key="test_key")
        assert generator._infer_query_type("INSERT INTO users VALUES (1, 'test')") == "INSERT"
    
    def test_update_query(self):
        """Test UPDATE query type detection."""
        generator = SQLGenerator(api_key="test_key")
        assert generator._infer_query_type("UPDATE users SET name='test'") == "UPDATE"
    
    def test_delete_query(self):
        """Test DELETE query type detection."""
        generator = SQLGenerator(api_key="test_key")
        assert generator._infer_query_type("DELETE FROM users WHERE id=1") == "DELETE"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
