
import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path


# Project root directory
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Log directory and file
LOG_DIR = PROJECT_ROOT / "logs"
LOG_FILE = LOG_DIR / "shree_pipeline.log"


def get_logger():

    # Create log directory if it doesn't exist
    LOG_DIR.mkdir(parents=True, exist_ok=True)

    # Create application logger
    logger = logging.getLogger("shree")
    logger.setLevel(logging.INFO)

    # Prevent duplicate log messages
    logger.propagate = False

    # Avoid adding duplicate handlers
    if logger.handlers:
        return logger

    # Common log format
    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )

    # 1. Console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)

    # 2. Rotating file handler
    file_handler = RotatingFileHandler(
        LOG_FILE,
        maxBytes=5 * 1024 * 1024,
        backupCount=5,
        encoding="utf-8"
    )
    file_handler.setLevel(logging.INFO)
    file_handler.setFormatter(formatter)

    # Register handlers
    logger.addHandler(console_handler)
    logger.addHandler(file_handler)

    return logger
