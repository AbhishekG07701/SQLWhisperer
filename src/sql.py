import logging
import re
import sqlite3

import pandas as pd

from src.config.config import ALLOWED_COMMANDS, FORBIDDEN_KEYWORDS

# Create a module-level logger
logger: logging.Logger = logging.getLogger(__name__)


def get_user_defined_tables(
    db_path: str,
) -> list[str]:
    """
    Retrieve names of all user-defined tables from a SQLite database.

    Args:
        db_path (str): Path to the SQLite database file.

    Returns:
        list[str]: A list of table names created by the user.
    """

    logger.info("Fetching user-defined tables from database: '%s'", db_path)

    # Connect to the SQLite database
    connection: sqlite3.Connection = sqlite3.connect(db_path)
    cursor: sqlite3.Cursor = connection.cursor()

    # SQL query to fetch only user-created tables
    query: str = (
        "SELECT name FROM sqlite_master "
        "WHERE type='table' AND name NOT LIKE 'sqlite_%';"
    )
    cursor.execute(query)

    # Extract table names from query results
    table_names: list[str] = [row[0] for row in cursor.fetchall()]
    logger.info("Number of user-defined tables found: %d", len(table_names))
    logger.debug("Found tables: %s", table_names)

    # Close the database connection
    connection.close()

    return table_names


def get_table_schemas(
    db_path: str,
    table_names: list[str],
) -> str:
    """
    Retrieve schema details for specified tables in a SQLite database.

    Args:
        db_path (str): Path to the SQLite database file.
        table_names (list[str]): List of table names to inspect.

    Returns:
        str: A formatted string describing the schema of each table, including column names, types, and primary key markers.
    """

    logger.info("Fetching table schemas from database: '%s'", db_path)

    # Connect to the SQLite database
    connection: sqlite3.Connection = sqlite3.connect(db_path)
    cursor: sqlite3.Cursor = connection.cursor()

    # Initialize schema description with a header
    schema_description: str = "### Relevant Table Schemas:\n"

    # Iterate through each table to fetch schema details
    for table_name in table_names:
        logger.debug("Fetching schema for table: '%s'", table_name)

        try:
            # Fetch column details
            cursor.execute(f"PRAGMA table_info({table_name});")
            columns: list[tuple] = cursor.fetchall()

            # Check if table exists and has columns
            if columns:
                schema_description += f"\nTable: {table_name}\n"

                # Append details for each column
                for column in columns:
                    column_name: str = column[1]
                    column_type: str = column[2]

                    # Mark primary key columns
                    is_primary_key: bool = column[5] == 1
                    primary_key_marker: str = " (Primary Key)" if is_primary_key else ""

                    schema_description += (
                        f"  - {column_name} ({column_type}){primary_key_marker}\n"
                    )
            else:
                # Log and record warning if table does not exist
                logger.warning(
                    "Table '%s' not found in database '%s'.",
                    table_name,
                    db_path,
                )
                schema_description += (
                    f"\n[WARNING] Table '{table_name}' not found in the database.\n"
                )

        except sqlite3.Error as error:
            # Handle errors during schema retrieval
            logger.error(
                "Error fetching schema for table '%s': %s",
                table_name,
                error,
            )
            schema_description += (
                f"\n[ERROR] Failed to fetch schema for table '{table_name}': {error}\n"
            )

    # Close the database connection
    connection.close()

    return schema_description


def run_sql(
    db_path: str,
    query: str,
) -> dict:
    """
    Execute a SQL query on a SQLite database and return the result.

    Args:
        db_path (str): Path to the SQLite database file.
        query (str): SQL query to execute.

    Returns:
        dict: A dictionary containing:
            - status (str): "success", "empty", or "error".
            - response (str): Query result as a markdown table, or a clear message describing the outcome.
    """

    logger.debug("Executing SQL query: %s", query)

    try:
        # Connect to the SQLite database and execute the query
        connection: sqlite3.Connection = sqlite3.connect(db_path)
        result_df: pd.DataFrame = pd.read_sql_query(query, connection)
        connection.close()

        # Check if the query returned no results
        if result_df.empty:
            logger.info("Query executed successfully but returned no results.")
            return {
                "status": "empty",
                "response": "Query executed successfully, but no results were found.",
            }

        # Convert the result DataFrame to a markdown table
        logger.info(
            "Query executed successfully with %d rows returned.", len(result_df)
        )
        return {
            "status": "success",
            "response": result_df.to_markdown(
                index=False,
            ),
        }

    # Handle SQL execution errors
    except sqlite3.Error as error:
        logger.error("Error while executing SQL query: %s", error)
        return {
            "status": "error",
            "response": f"An error occurred while executing the SQL query: {error}",
        }


def normalize_sql_query(
    query: str,
) -> str:
    """
    Clean and standardize a SQL query.

    This function removes comments, normalizes whitespace,
    and converts the query to uppercase for consistency.

    Args:
        query (str): Original SQL query string.

    Returns:
        str: A cleaned and normalized SQL query.
    """

    logger.info("Normalizing SQL query.")

    # Remove single-line and multi-line comments
    query_without_comments: str = re.sub(
        r"(--.*)|(/\*[\s\S]*?\*/)",
        "",
        query,
    )
    logger.debug(
        "Query after removing comments: %s",
        query_without_comments,
    )

    # Replace multiple whitespace characters with a single space and convert to uppercase
    normalized_query: str = " ".join(query_without_comments.split()).upper()
    logger.debug(
        "Normalized query: %s",
        normalized_query,
    )

    return normalized_query


def validate_sql_query(
    query: str,
) -> dict:
    """
    Validate a SQL query to ensure it is safe and read-only.

    Validation rules:
        1. Query must not be empty after normalization.
        2. Query must start with an allowed command (SELECT, PRAGMA, WITH).
        3. Query must not contain keywords that modify data or schema.

    Args:
        query (str): SQL query string to validate.

    Returns:
        dict: A dictionary containing:
            - is_valid (bool): True if the query is safe, otherwise False.
            - reason (str | None): Reason if invalid, otherwise None.
            - clean_query (str): Normalized version of the query.
    """

    normalized_query: str = normalize_sql_query(query)
    logger.info("Validating SQL query.")

    # Check if the query is empty after normalization
    if not normalized_query:
        logger.warning("Query is empty after normalization.")
        return {
            "is_valid": False,
            "reason": "Query is empty.",
            "clean_query": "",
        }

    # Allow only read-only SQL commands
    first_word: str = normalized_query.split()[0]

    if first_word not in ALLOWED_COMMANDS:
        logger.warning("Disallowed starting command detected: %s", first_word)
        return {
            "is_valid": False,
            "reason": (
                "Security violation: Query must start with one of "
                f"{', '.join(ALLOWED_COMMANDS)}."
            ),
            "clean_query": normalized_query,
        }

    # Check for forbidden keywords in the query
    for keyword in FORBIDDEN_KEYWORDS:
        if re.search(rf"\b{keyword}\b", normalized_query):
            logger.warning("Forbidden keyword detected: %s", keyword)
            return {
                "is_valid": False,
                "reason": (
                    f"Security violation: Forbidden keyword '{keyword}' detected."
                ),
                "clean_query": normalized_query,
            }

    logger.info("SQL query validation passed.")
    return {
        "is_valid": True,
        "reason": None,
        "clean_query": normalized_query,
    }
