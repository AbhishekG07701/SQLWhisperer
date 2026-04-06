import logging
from pathlib import Path

from openai.types.chat import ChatCompletionMessageParam

from src.config.config import DATA_DIR, DB_PATH, SCHEMA_FILE_PATH, TABLE_DATA_FILES
from src.database_setup import setup_database
from src.llm import generate_sql_from_text
from src.sql import run_sql

# Create a module-level logger
logger: logging.Logger = logging.getLogger(__name__)


def to_messages(history: list[dict]) -> list[ChatCompletionMessageParam]:
    """
    Convert UI chat history dicts into OpenAI chat API messages.
    """

    chat_messages: list[ChatCompletionMessageParam] = []

    for item in history:
        role = item.get("role")
        content_list = item.get("content", [])

        # Extract text from content
        for content_item in content_list:
            text = content_item.get("text")
            if text:
                chat_messages.append({"role": role, "content": text})

    return chat_messages


def chat(
    user_message: str,
    history: list[tuple[str, str]],
) -> str:
    """
    Process a user message to generate and execute a SQL query using an LLM,
    then return a formatted response.

    Steps:
        1. Ensure the database exists; initialize it if missing.
        2. Convert UI chat history into OpenAI message format.
        3. Generate a SQL query from the user's natural language input.
        4. Execute the SQL query and format the result for display.

    Args:
        user_message (str): Latest message from the user.
        history (list[tuple[str, str]]): UI conversation history where each
            tuple contains (user_message, assistant_message).

    Returns:
        str: Formatted response with the generated SQL and query results,
             or an error message if the process fails.
    """

    logger.info("Received new user message for SQL processing.")

    # Initialize the database if it does not exist
    if not Path(DB_PATH).exists():
        logger.info("Database not found. Initializing schema and sample data.")
        Path("DB").mkdir(parents=True, exist_ok=True)
        setup_database(
            db_path=DB_PATH,
            schema_file_path=SCHEMA_FILE_PATH,
            data_dir=DATA_DIR,
            table_data_files=TABLE_DATA_FILES,
        )
        logger.info("Database initialized successfully.")

    # Convert UI history to OpenAI chat API message format
    chat_history: list[ChatCompletionMessageParam] = (
        to_messages(history) if history is not None else []
    )

    try:
        # Generate a SQL query from the user's input
        sql_query: str = generate_sql_from_text(
            db_path=DB_PATH,
            user_query=user_message,
            chat_history=chat_history,
        )
        logger.debug("Generated SQL query: %s", sql_query)

        # Execute the generated SQL query
        sql_result: dict = run_sql(
            db_path=DB_PATH,
            query=sql_query,
        )
        status: str = sql_result["status"]
        query_output: str = sql_result["response"]
        logger.info("SQL execution completed with status: %s", status)

        # Build formatted response
        formatted_response: str = (
            f"### **Generated SQL:**\n```sql\n{sql_query}\n```\n\n"
        )

        if status == "success":
            formatted_response += f"**Result:**\n\n{query_output}"
        elif status == "empty":
            formatted_response += f"*{query_output}*"
        else:
            logger.warning("SQL execution returned an error.")
            formatted_response += f"*{query_output}*"

        return formatted_response

    except Exception as error:
        logger.error("SQL generation process failed: %s", error)
        return f"**Error:** {error}\n\nPlease try rephrasing your question."
