# SQLWhisperer

## Overview

**SQLWhisperer** is a conversational AI application that translates natural language questions into safe, executable SQL queries against a SQLite database. It targets a food-delivery domain (modelled after an app called **SwiftBite**) and exposes a Gradio-based chat interface so non-technical users can query structured data without writing SQL.

The core problem it solves: bridging the gap between business questions and database insights - without requiring SQL expertise, while enforcing strict read-only security at every step.

---

## Features

- **Natural language to SQL** - Converts free-text questions into syntactically correct SQL queries via an LLM.
- **Two-stage LLM pipeline** - First asks the LLM to identify only the *relevant* tables, then generates SQL using only those schemas (reduces prompt size and hallucination risk).
- **Security validation** - Enforces an allow-list of read-only commands (`SELECT`, `PRAGMA`, `WITH`) and a deny-list of dangerous keywords before any query touches the database.
- **Syntax pre-check** - Uses SQLite `EXPLAIN` to validate query syntax before execution, with automatic retry and error-feedback loop.
- **Markdown result rendering** - Query results are returned as formatted Markdown tables directly in the chat.
- **Conversational context** - Full chat history is passed to the LLM on each turn, supporting follow-up questions.
- **Auto database initialisation** - Creates and seeds the SQLite database from SQL files on first run if it doesn't exist.
- **Configurable logging** - Dual-mode logging: file-only or file + console, controlled via config.
- **Pre-loaded example queries** - Ten domain-specific example questions shown in the UI to help users get started.

---

## Tech Stack

| Layer | Tool / Library |
|---|---|
| Language | Python 3.x |
| UI Framework | [Gradio](https://www.gradio.app/) |
| LLM Client | OpenAI Python SDK (`openai`) |
| Database | SQLite 3 (via `sqlite3` stdlib) |
| Data handling | Pandas (`pd.read_sql_query`, `.to_markdown()`) |
| Config management | Custom `config.py` module |
| Logging | Python `logging` stdlib |
| Dependency management | `uv` (`uv.lock`, `pyproject.toml`) |

---

## Project Structure

```
TEXT-TO-SQL-GENERATOR/
├── DB/
│   └── swiftbite.db          # SQLite database (auto-created on first run)
├── logs/
│   └── sql_generator.log     # Application log file
├── sql/
│   ├── inserts/              # Per-table SQL INSERT files (seed data)
│   │   ├── users.sql
│   │   ├── restaurants.sql
│   │   ├── orders.sql
│   │   └── ... (14 tables total)
│   └── schema/
│       └── schema.sql        # DDL - CREATE TABLE statements
├── src/
│   ├── config/
│   │   ├── __init__.py
│   │   └── config.py         # Centralised constants: paths, prompts, LLM client, UI theme
│   ├── chat.py               # (referenced but logic lives in app.py in this bundle)
│   ├── database_setup.py     # DB initialisation helpers
│   ├── llm.py                # LLM call wrappers
│   ├── logger.py             # Logger factory (file + console handlers)
│   └── sql.py                # SQL normalisation, validation, execution helpers
├── app.py                    # Entry point - wires everything together, launches Gradio
├── .env                      # Environment variables (API key, model name, etc.)
├── pyproject.toml            # Project metadata and dependencies
├── requirements.txt          # Pip-compatible dependency list
└── uv.lock                   # Locked dependency tree (uv)
```

**Module responsibilities at a glance:**

- `app.py` - Orchestrates the full pipeline and hosts the Gradio chat loop.
- `src/config/config.py` - Single source of truth for all constants, system prompts, LLM client instantiation, and file paths.
- `src/logger.py` - Provides `get_file_logger()` and `get_console_logger()` factories.
- `src/database_setup.py` - Creates the schema and seeds the database from the `sql/` directory.
- `src/llm.py` - Thin wrappers around `CLIENT.chat.completions.create()`.
- `src/sql.py` - SQL normalisation (`normalize_sql_query`), safety validation (`validate_sql_query`), and execution (`run_sql`).
- `sql/schema/schema.sql` - Defines the 15-table SwiftBite schema.
- `sql/inserts/` - One SQL file per table with INSERT statements for sample data.

---

## Installation

**Prerequisites:** Python 3.10+, `uv` (recommended) or `pip`.

```bash
# 1. Clone the repository
git clone <repo-url>
cd text-to-sql-generator

# 2. Create and activate a virtual environment
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

# 3a. Install dependencies with uv (recommended)
uv sync

# 3b. Or install with pip
pip install -r requirements.txt

# 4. Configure environment variables
cp .env.example .env             # then edit .env with your values
```

---

## Configuration

Create a `.env` file in the project root with the following variables:

```dotenv
# LLM provider base URL (e.g. https://api.openai.com/v1)
OPENAI_BASE_URL=

# Your API key
OPENAI_API_KEY=

# Model identifier (e.g. gpt-4o, gpt-4o-mini)
MODEL_NAME=
```

All values are consumed by `src/config/config.py` and propagated throughout the app.

---

## Usage

```bash
python app.py
```

On first launch, the app will:
1. Detect that `DB/swiftbite.db` does not exist.
2. Execute `sql/schema/schema.sql` to create all tables.
3. Seed each table from the corresponding file in `sql/inserts/`.
4. Start the Gradio server (default: `http://127.0.0.1:7860`).

**Example questions you can ask:**

```
How many users are currently registered on the platform?
List the top 5 most expensive menu items.
Which restaurants have an average rating above 4?
What is the total revenue from delivered orders this month?
Which menu item has been ordered the most?
```

Results are returned inline as a Markdown table beneath the generated SQL query.

---

## Challenges & Decisions

**1. Schema injection scope**
Injecting all table schemas into every prompt would bloat the context and increase the chance of the LLM confusing unrelated tables. The two-stage design solves this by delegating table selection to a dedicated prompt, so only genuinely relevant schemas reach the SQL-generation step.

**2. SQL injection and destructive queries**
Using an LLM to generate arbitrary SQL is inherently risky. The validation layer applies both structural checks (allowed commands) and a keyword deny-list (e.g., `DROP`, `DELETE`, `INSERT`, `EXEC`) before any query reaches the database. `EXPLAIN` provides a final syntax safety net without executing the query.

**3. LLM output non-determinism**
LLM responses can be malformed, truncated, or improperly escaped. Both the table-filtering step (expecting a Python list literal) and the SQL-generation step (expecting JSON) have isolated retry loops with error feedback injected back into the prompt, making recovery automatic up to `MAX_RETRIES`.

**4. Gradio type compatibility**
Gradio's `ChatInterface` history format (`list[dict]` with nested content lists) differs from the OpenAI messages format. The `to_messages()` function bridges this gap, extracting plain text from the content list and re-shaping it into `{"role": ..., "content": ...}` dicts.

---

## Future Improvements
- **Structured Output** – Instead of relying on the LLM to return structured output on its own, use `Pydantic` to enforce structured output generation
- **Query explanation mode** - A toggle to request a plain-English explanation of the generated SQL alongside the results.
- **Database hot-swap** - Allow users to upload their own SQLite database or point to a different schema at runtime.
- **Streaming responses** - Gradio supports streaming; enabling it would improve perceived latency for large result sets.
