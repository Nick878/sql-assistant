"""
LLM client for SQL query generation using Anthropic's Claude API.
"""
import json
import logging
import re
from typing import List, Dict, Any, Optional
from anthropic import Anthropic
from src.models.schemas import SQLQuery
from src.llm.prompts import (
    SYSTEM_PROMPT,
    build_generation_prompt,
    build_refinement_prompt,
    build_explanation_prompt,
)

logger = logging.getLogger(__name__)


class SQLGenerator:
    """Generate SQL queries using Claude API."""
    
    def __init__(
        self,
        api_key: str,
        model: str = "claude-sonnet-4-20250514",
        max_tokens: int = 4096,
        temperature: float = 0.0,
    ):
        """
        Initialize SQL generator.
        
        Args:
            api_key: Anthropic API key
            model: Claude model to use
            max_tokens: Maximum tokens in response
            temperature: Sampling temperature (0 = deterministic)
        """
        self.client = Anthropic(api_key=api_key)
        self.model = model
        self.max_tokens = max_tokens
        self.temperature = temperature
    
    def generate_query(
        self,
        question: str,
        schema: str,
        dialect: str = "PostgreSQL",
        examples: Optional[List[Dict[str, Any]]] = None,
    ) -> SQLQuery:
        """
        Generate SQL query from natural language question.
        
        Args:
            question: Natural language question
            schema: Database schema description
            dialect: SQL dialect
            examples: Similar example queries for few-shot learning
            
        Returns:
            SQLQuery object with generated SQL and metadata
        """
        # Build prompt
        user_prompt = build_generation_prompt(
            question=question,
            schema=schema,
            dialect=dialect,
            examples=examples,
        )
        
        logger.info(f"Generating SQL for: {question}")
        
        try:
            # Call Claude API
            response = self.client.messages.create(
                model=self.model,
                max_tokens=self.max_tokens,
                temperature=self.temperature,
                system=SYSTEM_PROMPT,
                messages=[
                    {
                        "role": "user",
                        "content": user_prompt,
                    }
                ],
            )
            
            # Extract response text
            response_text = response.content[0].text
            
            # Parse JSON response
            result = self._parse_response(response_text)
            
            # Create SQLQuery object
            sql_query = SQLQuery(
                sql=result['sql'],
                explanation=result['explanation'],
                confidence=result.get('confidence', 0.8),
                tables_used=result.get('tables_used', []),
                query_type=self._infer_query_type(result['sql']),
            )
            
            logger.info(f"Generated SQL (confidence: {sql_query.confidence})")
            
            return sql_query
            
        except Exception as e:
            logger.error(f"SQL generation failed: {e}")
            raise
    
    def refine_query(
        self,
        original_sql: str,
        question: str,
        issues: List[str],
    ) -> SQLQuery:
        """
        Refine an existing query to fix issues.
        
        Args:
            original_sql: Original SQL query
            question: Original question
            issues: List of issues to fix
            
        Returns:
            Refined SQLQuery object
        """
        prompt = build_refinement_prompt(original_sql, question, issues)
        
        logger.info("Refining SQL query")
        
        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=self.max_tokens,
                temperature=self.temperature,
                system=SYSTEM_PROMPT,
                messages=[{"role": "user", "content": prompt}],
            )
            
            response_text = response.content[0].text
            result = self._parse_response(response_text)
            
            return SQLQuery(
                sql=result['sql'],
                explanation=result['explanation'],
                confidence=result.get('confidence', 0.8),
                tables_used=result.get('tables_used', []),
                query_type=self._infer_query_type(result['sql']),
            )
            
        except Exception as e:
            logger.error(f"Query refinement failed: {e}")
            raise
    
    def explain_query(self, sql: str) -> str:
        """
        Generate explanation for an existing SQL query.
        
        Args:
            sql: SQL query to explain
            
        Returns:
            Natural language explanation
        """
        prompt = build_explanation_prompt(sql)
        
        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=2048,
                temperature=0.0,
                messages=[{"role": "user", "content": prompt}],
            )
            
            return response.content[0].text
            
        except Exception as e:
            logger.error(f"Query explanation failed: {e}")
            raise
    
    def _parse_response(self, response_text: str) -> Dict[str, Any]:
        """
        Parse JSON response from Claude.
        
        Args:
            response_text: Raw response text
            
        Returns:
            Parsed dictionary
            
        Raises:
            ValueError: If response cannot be parsed
        """
        # Try to extract JSON from markdown code blocks
        json_match = re.search(r'```json\s*(.*?)\s*```', response_text, re.DOTALL)
        if json_match:
            response_text = json_match.group(1)
        
        # Try to parse as JSON
        try:
            result = json.loads(response_text)
            
            # Validate required fields
            if 'sql' not in result:
                raise ValueError("Response missing 'sql' field")
            if 'explanation' not in result:
                raise ValueError("Response missing 'explanation' field")
            
            return result
            
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse JSON response: {e}")
            logger.debug(f"Raw response: {response_text}")
            
            # Try to extract SQL from code blocks as fallback
            sql_match = re.search(r'```sql\s*(.*?)\s*```', response_text, re.DOTALL)
            if sql_match:
                sql = sql_match.group(1).strip()
                return {
                    'sql': sql,
                    'explanation': 'Generated SQL query',
                    'confidence': 0.5,
                    'tables_used': [],
                }
            
            raise ValueError(f"Could not parse LLM response as JSON: {e}")
    
    def _infer_query_type(self, sql: str) -> str:
        """
        Infer query type from SQL.
        
        Args:
            sql: SQL query
            
        Returns:
            Query type (SELECT, INSERT, UPDATE, etc.)
        """
        sql_upper = sql.strip().upper()
        
        for query_type in ['SELECT', 'INSERT', 'UPDATE', 'DELETE', 'CREATE', 'DROP', 'ALTER']:
            if sql_upper.startswith(query_type):
                return query_type
        
        return 'UNKNOWN'
