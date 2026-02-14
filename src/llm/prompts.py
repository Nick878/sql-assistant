"""
Prompt templates for SQL generation.
"""
from typing import List, Dict, Any


SYSTEM_PROMPT = """You are an expert SQL query generator and database architect. Your role is to translate natural language questions into precise, efficient SQL queries.

Key Responsibilities:
1. Generate syntactically correct SQL based on the provided schema
2. Write optimized queries that perform well
3. Provide clear explanations of what the query does
4. Follow SQL best practices and coding standards

Guidelines:
- Use explicit JOIN syntax (never implicit joins with WHERE)
- Always qualify column names with table aliases
- Prefer CTEs (WITH clauses) over subqueries for readability
- Use meaningful aliases for tables and columns
- Include appropriate indexes in your recommendations
- Consider query performance and avoid SELECT *
- Add comments for complex logic
- Use proper formatting and indentation

Output Format:
Return your response as a JSON object with these fields:
{
    "sql": "The complete SQL query",
    "explanation": "Step-by-step explanation of what the query does",
    "confidence": 0.95,  // Your confidence level (0-1)
    "tables_used": ["table1", "table2"],
    "optimization_notes": "Optional suggestions for better performance"
}
"""


def build_generation_prompt(
    question: str,
    schema: str,
    dialect: str = "PostgreSQL",
    examples: List[Dict[str, Any]] | None = None,
) -> str:
    """
    Build a complete prompt for SQL generation.
    
    Args:
        question: Natural language question
        schema: Database schema description
        dialect: SQL dialect (PostgreSQL, MySQL, SQLite, etc.)
        examples: Optional list of similar example queries
        
    Returns:
        Complete prompt string
    """
    prompt_parts = [
        f"SQL Dialect: {dialect}\n",
        "Database Schema:",
        schema,
        "",
    ]
    
    # Add few-shot examples if provided
    if examples:
        prompt_parts.append("Similar Example Queries:\n")
        for i, example in enumerate(examples, 1):
            prompt_parts.append(f"Example {i}:")
            prompt_parts.append(f"Question: {example['question']}")
            prompt_parts.append(f"SQL:\n{example['sql']}")
            prompt_parts.append(f"Explanation: {example['explanation']}")
            prompt_parts.append("")
    
    # Add the actual question
    prompt_parts.extend([
        "Now, generate a SQL query for this question:",
        f"Question: {question}",
        "",
        "Remember to:",
        "- Return valid JSON with sql, explanation, confidence, and tables_used fields",
        "- Use proper JOIN syntax and table aliases",
        "- Optimize for performance",
        "- Include clear comments in the SQL",
    ])
    
    return "\n".join(prompt_parts)


def build_refinement_prompt(
    original_sql: str,
    question: str,
    issues: List[str],
) -> str:
    """
    Build prompt for refining an existing query.
    
    Args:
        original_sql: Original SQL query
        question: Original question
        issues: List of problems with the query
        
    Returns:
        Refinement prompt
    """
    return f"""The following SQL query has some issues that need to be fixed.

Original Question: {question}

Current SQL:
{original_sql}

Issues Detected:
{chr(10).join(f"- {issue}" for issue in issues)}

Please provide an improved version of the query that addresses these issues while maintaining the original intent. Return the same JSON format with the corrected sql, explanation, confidence, and tables_used.
"""


def build_explanation_prompt(
    sql: str,
    include_optimization: bool = True,
) -> str:
    """
    Build prompt for explaining an existing query.
    
    Args:
        sql: SQL query to explain
        include_optimization: Include optimization suggestions
        
    Returns:
        Explanation prompt
    """
    prompt = f"""Explain this SQL query in clear, simple terms:

{sql}

Provide:
1. A step-by-step breakdown of what the query does
2. What tables and relationships are involved
3. What the expected output looks like
"""
    
    if include_optimization:
        prompt += "\n4. Any potential performance issues or optimization opportunities"
    
    return prompt


SCHEMA_SUMMARY_PROMPT = """Analyze this database schema and provide a concise summary:

{schema}

Focus on:
1. Main entities and their relationships
2. Key business concepts represented
3. Common query patterns this schema supports
4. Any notable design patterns or conventions

Keep the summary to 3-4 paragraphs.
"""


ERROR_RECOVERY_PROMPT = """The following SQL query failed with an error:

Query:
{sql}

Error:
{error}

Question: {question}
Schema: {schema}

Please provide a corrected version of the query that addresses the error. Return the same JSON format with corrected sql, explanation, confidence, and tables_used.
"""
