import logging
import sqlite3
from pathlib import Path

# Create a module-level logger
logger: logging.Logger = logging.getLogger(__name__)


def setup_database(
    db_path: str,
    schema_file_path: str,
    data_dir: str,
    table_data_files: list[str],
) -> None:
    """
    Set up a SQLite database by creating the schema and loading table data.

    This function:
    - Creates the database schema from the provided SQL file.
    - Inserts data into tables from the specified SQL data files.

    Args:
        db_path (str): Path to the SQLite database file.
        schema_file_path (str): Path to the SQL schema file.
        data_dir (str): Directory containing SQL data files.
        table_data_files (List[str]): Names of SQL files to load data from.

    Raises:
        FileNotFoundError: If the schema file or any data file is missing.
        Exception: If executing schema or inserting data fails.
    """

    # Check if the schema file exists
    schema_path = Path(schema_file_path)
    if not schema_path.exists():
        raise FileNotFoundError("Schema file not found: '%s'", schema_file_path)

    # Connect to SQLite database
    logger.info("Connecting to SQLite database: '%s'", db_path)
    connection: sqlite3.Connection = sqlite3.connect(db_path)
    cursor: sqlite3.Cursor = connection.cursor()

    try:
        # Create database schema
        logger.info("Creating database schema from '%s'", schema_file_path)

        # Read schema file
        with schema_path.open() as schema_file:
            schema_sql: str = schema_file.read()
        cursor.executescript(schema_sql)
        logger.debug("Database schema executed successfully")

    except Exception as error:
        raise Exception("Failed to execute schema: %s", error) from error

    # Insert data into tables
    logger.info("Inserting data into database '%s'", db_path)
    for file_name in table_data_files:
        # Check if the data file exists
        data_file_path: Path = Path(data_dir) / file_name
        if not data_file_path.exists():
            raise FileNotFoundError("Data file not found: '%s'", data_file_path)
        logger.debug("Inserting data from '%s'", data_file_path.name)

        try:
            # Read data file
            with data_file_path.open() as data_file:
                data_sql: str = data_file.read()
            cursor.executescript(data_sql)

        except Exception as error:
            raise Exception(
                "Failed to insert data into '%s' table: '%s'",
                data_file_path.stem,
                error,
            ) from error

    connection.commit()  # Commit all changes
    connection.close()  # Close connection
    logger.debug("Database setup completed successfully and changes committed")
