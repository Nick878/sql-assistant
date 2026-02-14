# Quick Start Guide

Get up and running with SQL Assistant in 5 minutes.

## Prerequisites

- Python 3.11 or higher
- Anthropic API key ([get one here](https://console.anthropic.com/))
- PostgreSQL or SQLite

## Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/sql-assistant.git
cd sql-assistant

# Create and activate virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Setup environment
cp .env.example .env
# Edit .env and add your ANTHROPIC_API_KEY
```

## Initialize Database

```bash
# This creates a sample e-commerce database with test data
python scripts/init_database.py
```

You should see:
```
✅ Database ready to use!
Database contains:
  - 5 customers
  - 10 products
  - 8 orders
```

## Try It Out

### Single Question Mode

```bash
python -m src.main "Show me all customers from New York"
```

### Interactive Mode

```bash
python -m src.main
```

Then ask questions like:
- "Show top 10 best-selling products"
- "Total revenue by product category"
- "Customers who haven't ordered in the last 30 days"
- "Average order value per customer"

### Special Commands

- `schema` - View database schema
- `exit` or `quit` - Exit interactive mode

## Example Output

```
┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ Question: Show top 5 customers by revenue   ┃
┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛

Generated SQL:
┌────────────────────────────────────────────────┐
│ SELECT                                         │
│   c.first_name,                               │
│   c.last_name,                                │
│   SUM(o.total_amount) as total_revenue       │
│ FROM customers c                              │
│ JOIN orders o ON c.customer_id = o.customer_id│
│ GROUP BY c.customer_id                        │
│ ORDER BY total_revenue DESC                   │
│ LIMIT 5                                       │
└────────────────────────────────────────────────┘

Explanation: This query joins customers with their orders...
Confidence: 95%
Tables Used: customers, orders

✓ Query executed in 12.34ms
✓ Returned 5 rows
```

## Next Steps

1. **Customize the database**: Edit `data/sample_schema.sql` to match your domain
2. **Add more test data**: Use `scripts/generate_sample_data.py` 
3. **Explore the code**: Check out `src/` to understand the architecture
4. **Run tests**: `pytest tests/ -v`
5. **Read the docs**: See `docs/` for detailed documentation

## Troubleshooting

### "ANTHROPIC_API_KEY not found"
- Make sure you've created `.env` file from `.env.example`
- Add your API key: `ANTHROPIC_API_KEY=sk-ant-...`

### "Failed to connect to database"
- Run `python scripts/init_database.py` to create the database
- Check your `DATABASE_URL` in `.env`

### "Module not found"
- Make sure you're in the virtual environment: `source venv/bin/activate`
- Reinstall dependencies: `pip install -r requirements.txt`

## Getting Help

- Check the [README](README.md) for full documentation
- Look at [examples](docs/examples.md) for more query patterns
- Review [architecture](docs/architecture.md) to understand the system

Happy querying! 🎉
