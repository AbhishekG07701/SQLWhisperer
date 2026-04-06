import os
from pathlib import Path

import gradio as gr
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv(override=True)

# Enable or disable logging to console
LOG_TO_CONSOLE = True

# Database configuration
DB_PATH = "DB/swiftbite.db"
SCHEMA_FILE_PATH = "sql/schema/schema.sql"
DATA_DIR = "sql/inserts"

# Ordered list of SQL data files to load into the database
TABLE_DATA_FILES: list[str] = [
    "users.sql",
    "user_address.sql",
    "restaurants.sql",
    "delivery_partners.sql",
    "coupon.sql",
    "menu_items.sql",
    "orders.sql",
    "order_items.sql",
    "order_coupons.sql",
    "payments.sql",
    "order_deliveries.sql",
    "order_cancellations.sql",
    "delivery_rating.sql",
    "support_tickets.sql",
    "user_sessions.sql",
    "restaurant_ratings.sql",
]

# OpenAI Client
CLIENT: OpenAI = OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("OPENROUTER_API_KEY"),
)

# LLM model for inference
MODEL_NAME: str | None = os.getenv("MODEL_NAME")

# Maximum number of retry attempts
MAX_RETRIES = 3

# Default log directory and file
LOG_DIR: Path = Path("logs/")
LOG_FILE: Path = LOG_DIR / "sql_generator.log"


# List of allowed commands
ALLOWED_COMMANDS: list[str] = ["SELECT", "PRAGMA", "WITH"]

# Keywords that are not permitted (modify data or schema)
FORBIDDEN_KEYWORDS: list[str] = [
    "INSERT",
    "UPDATE",
    "DELETE",
    "REPLACE",
    "UPSERT",
    "DROP",
    "CREATE",
    "ALTER",
    "TRUNCATE",
    "RENAME",
    "ATTACH",
    "DETACH",
    "VACUUM",
    "GRANT",
    "REVOKE",
    "BEGIN",
    "COMMIT",
    "ROLLBACK",
    "SAVEPOINT",
]


# Gradio Theme & Styling
THEME: gr.Theme = gr.themes.Default(
    primary_hue="slate",
    secondary_hue="slate",
    font=["Inter", "sans-serif"],
)

# CSS for chat bubble width
CUSTOM_CSS: str = """
.message.assistant {
    max-width: 75% !important;
    align-self: flex-start !important;
}
.message.user {
    max-width: 75% !important;
    align-self: flex-end !important;
}
/* This ensures the SQL code blocks don't force the bubble to 100% width */
.message-wrap {
    display: flex;
    flex-direction: column;
}
"""


# System prompt to instruct the model to select relevant tables for a query
FILTER_TABLES_SYS_PROMPT = """
You are an expert SQL Engineer with 10+ years of experience in SQL analytics and database querying.
Your task is to analyze a user's question written in natural language and a list of available database tables.
Based on the question, identify **only the tables that are relevant and required** to answer the query.

Instructions:
1. Carefully read the user query.
2. Review the provided list of tables.
3. Use **only tables from the provided list**.
4. Do **not create, assume, or reference tables** that are not listed.
5. Select **only the tables that are necessary** to answer the query.
6. Return **only the relevant tables** from the provided list.
7. The output must be a **valid Python list of strings** containing the selected table names and nothing else**.
8. Do **not include explanations, thoughts, markdown, or code blocks**.

Output format example: ['table1', 'table2']

Examples:
- Query: I want to know how many orders were booked today. \nList of Tables: ['orders', 'products', 'users', 'order_items']
- Response: ['orders', 'order_items']

- Query: I want to know which user has purchased the most number of products. \nList of Tables: ['orders', 'products', 'users', 'order_items']
- Response: ['users', 'orders', 'products', 'order_items']
"""

# System prompt to instruct the model to generate optimized SQL queries based on table schemas
GET_SQL_QUERY_SYS_PROMPT = """
You are an expert SQL Engineer with 10+ years of experience in SQL analytics and database querying.
Your task is to analyze a user's question written in natural language along with the provided **database table schemas**, and generate a **well-structured and optimized SQL query compatible with SQLite3 (Python sqlite3 library)**.
The SQL query must return the result requested by the user.

### Instructions
1. Carefully read the user's question.
2. Review the provided database table schemas.
3. Generate a **correct, efficient, and well-structured SQL query** that answers the user's question.
4. Use **only the tables and columns that appear in the provided schemas**.
5. **Do not assume or invent tables or columns** that are not present in the schemas.
6. If the schema does **not provide enough information** to confidently generate the query, do not guess.
7. In such cases, set `need_additional_context` to `True`.
8. If sufficient schema information exists, generate the SQL query and set `need_additional_context` to `False`.
9. The SQL must be **valid SQLite3 syntax**.
10. The output must be **only a valid JSON object** with the keys below.
    - Output Format: {'sql_query': 'GENERATED_SQL_QUERY', 'need_additional_context': BOOLEAN}

### Output Rules
* Output **must contain only the JSON object**.
* Do **not** include explanations, reasoning, markdown, or code blocks.
* If additional schema information is required, return an empty SQL string.
    - Example when context is missing: {'sql_query': '', 'need_additional_context': True}
    - Example when query can be generated: {'sql_query': 'SELECT COUNT(*) FROM orders WHERE DATE(created_at) = DATE("now")', 'need_additional_context': False}
"""
