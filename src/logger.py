# Import required modules
import logging

from src.config.config import LOG_DIR, LOG_FILE


def get_file_logger() -> logging.Logger:
    """
    Create and return a configured root logger that writes logs to a file.

    This function:
    - Removes existing handlers to prevent duplicate logs.
    - Ensures the log directory exists.
    - Configures a file handler with a standard log format.

    Returns:
        logging.Logger: Configured root logger instance.
    """

    # Remove existing handlers to avoid duplicate log entries
    for existing_handler in logging.root.handlers[:]:
        logging.root.removeHandler(existing_handler)

    # Ensure the log directory exists
    LOG_DIR.mkdir(parents=True, exist_ok=True)

    # Get the root logger and set log level
    logger: logging.Logger = logging.getLogger()
    logger.setLevel(logging.INFO)

    # Create a file handler for logging
    file_handler: logging.Handler = logging.FileHandler(
        LOG_FILE,
        mode="a",
        encoding="utf-8",
    )
    file_handler.setLevel(logging.INFO)

    # Define and set log message format
    formatter = logging.Formatter(
        "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    )
    file_handler.setFormatter(formatter)

    # Add file handler to the logger
    logger.addHandler(file_handler)

    return logger


def get_console_logger(
    logger: logging.Logger | None = None,
) -> logging.Logger:
    """
    Add a console (stream) handler to the given logger.

    If no logger is provided, the root logger is used.

    Args:
        logger (Optional[logging.Logger]): Logger to attach the console handler to.

    Returns:
        logging.Logger: Logger with the console handler attached.
    """

    # Use root logger if none is provided
    if logger is None:
        logger = logging.getLogger()
        logger.setLevel(logging.INFO)

    # Create console handler for output to stdout
    console_handler: logging.StreamHandler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)

    # Define and set log message format for console output
    formatter = logging.Formatter("%(asctime)s - %(levelname)s - %(message)s")
    console_handler.setFormatter(formatter)

    # Add console handler to the logger
    logger.addHandler(console_handler)

    return logger
