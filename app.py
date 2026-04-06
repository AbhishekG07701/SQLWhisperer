# Import required modules
import logging
import sys
from pathlib import Path

import gradio as gr

from src.chat import chat
from src.config.config import CUSTOM_CSS, LOG_TO_CONSOLE, THEME
from src.logger import get_console_logger, get_file_logger

# Add 'src' directory to the Python path for module imports
sys.path.insert(0, str(Path(__file__).parent / "src"))


def main() -> None:
    """
    Entry point for the Text-to-SQL Gradio app.

    Configures logging and launches the interactive chat interface
    that converts natural language questions into SQL queries.
    """

    # Configure logging
    if LOG_TO_CONSOLE:
        logger: logging.Logger = get_console_logger(get_file_logger())
    else:
        logger: logging.Logger = get_file_logger()

    # Launch Gradio App
    with gr.Blocks(title="SQLWhisperer") as demo:
        # Centered container for the chat interface
        with gr.Column(scale=1):
            gr.Markdown("# **SQLWhisperer: AI-Powered Text-to-SQL Generator**")
            gr.Markdown(
                "Transform your questions into data insights using natural language."
            )

            # Main chat interface component
            chat_interface = gr.ChatInterface(
                fn=chat,
                chatbot=gr.Chatbot(height=550, show_label=False),
                textbox=gr.Textbox(
                    placeholder="Enter your question here...",
                    container=False,
                    scale=7,
                ),
                # Example questions to help users get started
                examples=[
                    "How many users are currently registered on the platform?",
                    "List the top 5 most expensive menu items.",
                    "Which users have more than 2 saved addresses?",
                    "What is the total revenue from delivered orders this month?",
                    "Show the average order value for each user.",
                    "List all active delivery partners who use a car.",
                    "How many orders were cancelled by customers in the last 7 days?",
                    "Which menu item has been ordered the most?",
                    "What is the average delivery time for each delivery partner?",
                    "Which restaurants have an average rating above 4?",
                ],
                cache_examples=False,
            )

        gr.Markdown("---")
        gr.Markdown(
            "**System Note:** All queries are validated against a security allow-list. "
            "The agent retrieves schema context dynamically before generating SQL."
        )

        # Launch the Gradio demo
        demo.launch(
            theme=THEME,
            css=CUSTOM_CSS,
            debug=True,
        )


if __name__ == "__main__":
    main()
