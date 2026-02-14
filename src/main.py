#!/usr/bin/env python3
"""
SQL Assistant CLI - Main entry point.
"""
import os
import sys
import logging
from pathlib import Path
from dotenv import load_dotenv
from rich.console import Console
from rich.panel import Panel
from rich.syntax import Syntax
from rich.table import Table

from src.database import DatabaseConnection, SchemaParser, QueryExecutor
from src.llm import SQLGenerator
from src.models import QueryRequest, SQLQuery

# Load environment variables
load_dotenv()

# Setup logging
logging.basicConfig(
    level=os.getenv("LOG_LEVEL", "INFO"),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

# Rich console for pretty output
console = Console()


class SQLAssistant:
    """Main SQL Assistant orchestrator."""
    
    def __init__(self):
        """Initialize the assistant with all components."""
        
        # Get configuration from environment
        self.database_url = os.getenv(
            "DATABASE_URL",
            "sqlite:///data/sql_assistant.db"
        )
        self.api_key = os.getenv("ANTHROPIC_API_KEY")
        
        if not self.api_key:
            raise ValueError(
                "ANTHROPIC_API_KEY not found in environment. "
                "Please set it in your .env file."
            )
        
        # Initialize components
        console.print("[yellow]Initializing SQL Assistant...[/yellow]")
        
        self.db = DatabaseConnection(self.database_url)
        self.schema_parser = SchemaParser(self.db)
        self.query_executor = QueryExecutor(
            self.db,
            max_execution_time=int(os.getenv("MAX_QUERY_EXECUTION_TIME_SECONDS", 30)),
            allow_destructive=os.getenv("ALLOW_DESTRUCTIVE_QUERIES", "false").lower() == "true",
        )
        self.sql_generator = SQLGenerator(
            api_key=self.api_key,
            model=os.getenv("MODEL_NAME", "claude-sonnet-4-20250514"),
            temperature=float(os.getenv("TEMPERATURE", 0.0)),
        )
        
        # Test database connection
        if not self.db.test_connection():
            raise ConnectionError(
                "Failed to connect to database. "
                "Please check your DATABASE_URL and ensure the database is initialized."
            )
        
        console.print("[green]✓ SQL Assistant ready![/green]\n")
    
    def ask(
        self,
        question: str,
        execute: bool = False,
        explain_plan: bool = False,
    ) -> SQLQuery:
        """
        Ask a question and get SQL query.
        
        Args:
            question: Natural language question
            execute: Whether to execute the query
            explain_plan: Whether to show execution plan
            
        Returns:
            SQLQuery object
        """
        console.print(Panel(f"[bold blue]Question:[/bold blue] {question}"))
        
        # Get schema description
        with console.status("[yellow]Analyzing database schema...[/yellow]"):
            schema_desc = self.schema_parser.get_schema_description()
        
        # Generate SQL
        with console.status("[yellow]Generating SQL query...[/yellow]"):
            sql_query = self.sql_generator.generate_query(
                question=question,
                schema=schema_desc,
            )
        
        # Display generated SQL
        console.print("\n[bold green]Generated SQL:[/bold green]")
        syntax = Syntax(sql_query.sql, "sql", theme="monokai", line_numbers=True)
        console.print(syntax)
        
        console.print(f"\n[bold]Explanation:[/bold] {sql_query.explanation}")
        console.print(f"[bold]Confidence:[/bold] {sql_query.confidence:.0%}")
        console.print(f"[bold]Tables Used:[/bold] {', '.join(sql_query.tables_used)}")
        
        # Validate query
        is_safe, warnings = self.query_executor.validate_query(sql_query.sql)
        
        if warnings:
            console.print("\n[yellow]⚠️  Warnings:[/yellow]")
            for warning in warnings:
                console.print(f"  • {warning}")
        
        if not is_safe:
            console.print("\n[red]❌ Query failed safety checks and will not be executed.[/red]")
            return sql_query
        
        # Show execution plan if requested
        if explain_plan:
            with console.status("[yellow]Analyzing query plan...[/yellow]"):
                plan = self.query_executor.explain_query(sql_query.sql)
                console.print("\n[bold]Execution Plan:[/bold]")
                console.print(plan)
        
        # Execute query if requested
        if execute:
            console.print("\n[yellow]Executing query...[/yellow]")
            
            try:
                result = self.query_executor.execute_query(sql_query)
                
                console.print(f"\n[green]✓ Query executed in {result.execution_time_ms:.2f}ms[/green]")
                console.print(f"[green]✓ Returned {result.row_count} rows[/green]\n")
                
                # Display results in a table
                if result.rows:
                    self._display_results(result.columns, result.rows[:10])
                    
                    if result.row_count > 10:
                        console.print(f"\n[dim]... and {result.row_count - 10} more rows[/dim]")
                
            except Exception as e:
                console.print(f"\n[red]❌ Execution failed: {e}[/red]")
        
        return sql_query
    
    def _display_results(self, columns: list, rows: list[dict]):
        """Display query results in a rich table."""
        table = Table(show_header=True, header_style="bold magenta")
        
        # Add columns
        for col in columns:
            table.add_column(col)
        
        # Add rows
        for row in rows:
            table.add_row(*[str(row.get(col, '')) for col in columns])
        
        console.print(table)
    
    def interactive_mode(self):
        """Run in interactive mode."""
        console.print(Panel(
            "[bold cyan]SQL Assistant - Interactive Mode[/bold cyan]\n"
            "Ask questions in natural language to generate SQL queries.\n"
            "Commands: 'exit' or 'quit' to exit, 'schema' to show database schema",
            title="Welcome",
        ))
        
        while True:
            try:
                question = console.input("\n[bold green]Ask a question:[/bold green] ").strip()
                
                if not question:
                    continue
                
                if question.lower() in ['exit', 'quit', 'q']:
                    console.print("[yellow]Goodbye![/yellow]")
                    break
                
                if question.lower() == 'schema':
                    schema = self.schema_parser.get_schema_description()
                    console.print(Panel(schema, title="Database Schema"))
                    continue
                
                # Ask question with execution
                self.ask(question, execute=True)
                
            except KeyboardInterrupt:
                console.print("\n[yellow]Goodbye![/yellow]")
                break
            except Exception as e:
                console.print(f"[red]Error: {e}[/red]")
    
    def close(self):
        """Cleanup resources."""
        self.db.close()


def main():
    """Main CLI entry point."""
    
    if len(sys.argv) < 2:
        # Interactive mode
        assistant = SQLAssistant()
        try:
            assistant.interactive_mode()
        finally:
            assistant.close()
    else:
        # Single question mode
        question = " ".join(sys.argv[1:])
        
        assistant = SQLAssistant()
        try:
            assistant.ask(question, execute=True)
        finally:
            assistant.close()


if __name__ == "__main__":
    main()
