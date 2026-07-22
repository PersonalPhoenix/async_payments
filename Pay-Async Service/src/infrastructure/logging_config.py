import logging
import sys
import os
from datetime import datetime

class MicrosecondFormatter(logging.Formatter):
    def formatTime(self, record, datefmt=None) -> str:
        dt = datetime.fromtimestamp(record.created)
        return dt.strftime(datefmt or "%Y-%m-%d %H:%M:%S.%f")

def setup_logging() -> None:
    """Configures global logging for the application."""
    log_level_str = os.getenv("LOG_LEVEL", "INFO").upper()
    log_level = getattr(logging, log_level_str, logging.INFO)

    # Clean format with microseconds
    formatter = MicrosecondFormatter(
        fmt="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S.%f"
    )

    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(formatter)

    # Root logger configuration
    root_logger = logging.getLogger()
    root_logger.setLevel(log_level)

    root_logger.handlers = []
    root_logger.addHandler(console_handler)

    # Propagate uvicorn log messages to the root logger for unified formatting
    for logger_name in ("uvicorn", "uvicorn.error", "uvicorn.access"):
        uv_logger = logging.getLogger(logger_name)
        uv_logger.handlers = []
        uv_logger.propagate = True
