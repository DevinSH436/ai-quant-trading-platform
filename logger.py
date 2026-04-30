
import logging
from config import LOG_FILE


def setup_logger():
    logger = logging.getLogger("StockAI")
    logger.setLevel(logging.INFO)

    # Prevent duplicate handlers if reloaded
    if not logger.handlers:

        file_handler = logging.FileHandler(LOG_FILE)
        file_handler.setLevel(logging.INFO)

        formatter = logging.Formatter(
            "%(asctime)s - %(levelname)s - %(message)s"
        )
        file_handler.setFormatter(formatter)

        logger.addHandler(file_handler)

    return logger


# Create global logger instance
logger = setup_logger()
