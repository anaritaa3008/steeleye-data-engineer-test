import logging
import logging.handlers
from typing import Optional

from src.config import LOG_FILE, LOG_FORMAT, LOG_LEVEL


class LoggerSetup:
    _configured_loggers: dict[str, logging.Logger] = {}

    @staticmethod
    def get_logger(name: str, level: Optional[str] = None) -> logging.Logger:

        if name in LoggerSetup._configured_loggers:
            return LoggerSetup._configured_loggers[name]

        logger = logging.getLogger(name)
        logger.setLevel(level or LOG_LEVEL)

        # Clear any existing handlers to avoid duplicates
        logger.handlers.clear()

        # Console handler
        console_handler = logging.StreamHandler()
        console_handler.setLevel(level or LOG_LEVEL)
        console_formatter = logging.Formatter(LOG_FORMAT)
        console_handler.setFormatter(console_formatter)
        logger.addHandler(console_handler)

        # File handler with rotation
        try:
            file_handler = logging.handlers.RotatingFileHandler(
                LOG_FILE,
                maxBytes=10485760,  # 10MB
                backupCount=5,
            )
            file_handler.setLevel(level or LOG_LEVEL)
            file_formatter = logging.Formatter(LOG_FORMAT)
            file_handler.setFormatter(file_formatter)
            logger.addHandler(file_handler)
        except (IOError, OSError) as e:
            logger.warning(f"Could not create log file handler: {e}")

        logger.propagate = False  # prevents propagation to root logger

        LoggerSetup._configured_loggers[name] = logger
        return logger
