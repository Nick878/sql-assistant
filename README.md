# SQL Assistant 🤖

An intelligent SQL query assistant that uses LLMs and RAG to generate, optimize, and explain database queries from natural language.

## 🎯 Project Goals

This project demonstrates production-grade skills in:
- **Python Engineering**: Async patterns, type safety, clean architecture
- **SQL Mastery**: Query generation, optimization, performance analysis
- **LLM Development**: RAG implementation, prompt engineering, evaluation
- **Data Engineering**: Schema management, caching, query execution

## 🏗️ Architecture

```
User Question → Context Builder → LLM → SQL Generation → Validation → Execution → Result + Explanation
                     ↓
              [Vector Store]
              [Schema Cache]
              [Query History]
```

## 🚀 Features

### Phase 1 (✅ Current)
- [x] Database schema introspection
- [x] Basic SQL generation via Claude API
- [x] Query validation and safety checks
- [x] CLI interface
- [ ] Sample e-commerce database with synthetic data

### Phase 2 (🚧 Planned)
- [ ] RAG with vector embeddings
- [ ] Few-shot learning from query history
- [ ] Semantic caching
- [ ] Context-aware schema selection

### Phase 3 (📋 Roadmap)
- [ ] Query performance analysis (EXPLAIN)
- [ ] Automatic query optimization
- [ ] Index suggestions
- [ ] Performance feedback loop

### Phase 4 (💡 Future)
- [ ] FastAPI REST interface
- [ ] Query result visualization
- [ ] Natural language result summaries
- [ ] Slack/Discord bot integration

## 🛠️ Tech Stack

- **Python 3.11+**
- **Database**: PostgreSQL / SQLite
- **LLM**: Anthropic Claude (Sonnet 4.5)
- **Vector Store**: ChromaDB / FAISS
- **Embeddings**: sentence-transformers
- **API**: FastAPI (planned)
- **Cache**: Redis (planned)

## 📦 Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/sql-assistant.git
cd sql-assistant

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set up environment variables
cp .env.example .env
# Add your ANTHROPIC_API_KEY to .env
```

## 🏃 Quick Start

```bash
# Initialize sample database
python scripts/init_database.py

# Run CLI
python -m src.main "Show me top 10 customers by revenue"

# Run tests
pytest tests/
```

## 📖 Usage Examples

```python
from src.assistant import SQLAssistant

assistant = SQLAssistant()

# Generate a query
result = assistant.ask("Find customers who haven't ordered in 3 months")
print(result.sql)
print(result.explanation)

# Execute and get results
data = assistant.execute(result.sql)
print(data)
```

## 🧪 Testing

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src tests/

# Run specific test category
pytest tests/test_sql_generation.py -v
```

## 📁 Project Structure

```
sql-assistant/
├── src/
│   ├── database/           # Database connection and schema management
│   │   ├── connection.py
│   │   ├── schema_parser.py
│   │   └── query_executor.py
│   ├── llm/                # LLM integration and prompts
│   │   ├── client.py
│   │   └── prompts.py
│   ├── rag/                # RAG and embeddings
│   │   ├── embeddings.py
│   │   └── context_builder.py
│   ├── optimization/       # Query analysis and optimization
│   │   ├── analyzer.py
│   │   └── refiner.py
│   ├── models/             # Pydantic models
│   │   └── schemas.py
│   ├── assistant.py        # Main assistant class
│   └── main.py             # CLI entry point
├── tests/
│   ├── test_sql_generation.py
│   ├── test_query_executor.py
│   └── fixtures/
├── scripts/
│   ├── init_database.py
│   └── generate_sample_data.py
├── data/
│   └── sample_schema.sql
├── docs/
│   ├── architecture.md
│   └── examples.md
├── .env.example
├── .gitignore
├── requirements.txt
├── setup.py
└── README.md
```

## 🎓 Learning Objectives

This project is designed to demonstrate:

1. **Clean Architecture**: Separation of concerns, dependency injection
2. **Type Safety**: Full typing with Pydantic and mypy
3. **Testing**: Unit tests, integration tests, fixtures
4. **LLM Engineering**: Prompt engineering, evaluation, RAG
5. **Performance**: Query optimization, caching, profiling
6. **Production Readiness**: Error handling, logging, monitoring

## 🤝 Contributing

This is a learning project, but suggestions are welcome! Feel free to:
- Open issues for bugs or feature ideas
- Submit PRs with improvements
- Share interesting queries or use cases

## 📝 Development Log

See [CHANGELOG.md](CHANGELOG.md) for detailed progress updates.

## 📚 Resources

- [Anthropic Claude API Docs](https://docs.anthropic.com)
- [PostgreSQL Performance Tips](https://wiki.postgresql.org/wiki/Performance_Optimization)
- [RAG Best Practices](https://www.anthropic.com/research/retrieval-augmented-generation)

## 📄 License

MIT License - see [LICENSE](LICENSE) for details

## 👤 Author

Your Name - [GitHub](https://github.com/yourusername) | [LinkedIn](https://linkedin.com/in/yourprofile)

---

**Status**: 🚧 Active Development - Phase 1 in progress
