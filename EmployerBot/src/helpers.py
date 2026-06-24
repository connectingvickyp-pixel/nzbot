import logging
import os
from src import config

# Singleton logger
_logger = None

def get_logger():
    """Returns the logger instance, initializing it if necessary."""
    global _logger
    if _logger is None:
        os.makedirs(os.path.dirname(config.LOG_FILE), exist_ok=True)
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s [%(levelname)s] %(message)s',
            handlers=[
                logging.FileHandler(config.LOG_FILE),
                logging.StreamHandler()
            ]
        )
        _logger = logging.getLogger("EmployerBot")
    return _logger

def log_message(message, level="info"):
    """Logs a message at the specified level."""
    logger = get_logger()
    if level == "info":
        logger.info(message)
    elif level == "error":
        logger.error(message)
    elif level == "warning":
        logger.warning(message)

def clean_text(text):
    """Trims whitespace."""
    if text:
        return text.strip()
    return ""
