import logging, sys
from logging.handlers import RotatingFileHandler
from pythonjsonlogger import jsonlogger
from pathlib import Path
import os

LOGGER_NAME = "app"

def build_logger() -> logging.Logger:
    logger = logging.getLogger(LOGGER_NAME)
    if logger.handlers:
        return logger  

    logger.setLevel(getattr(logging, 'INFO', logging.INFO))

    json_fmt = jsonlogger.JsonFormatter(
        '%(asctime)s %(levelname)s %(name)s %(message)s %(pathname)s %(lineno)d '
        '%(process)d %(threadName)s'
    )
    os.makedirs(Path('my_logging/logs'), exist_ok=True)
    log_file = Path('my_logging/logs') / "app.log"
    file_handler = RotatingFileHandler(
        log_file, maxBytes=1024 * 1024 * 10,  # 100 MB
        backupCount=5, encoding="utf-8"
    )
    file_handler.setFormatter(json_fmt)
    file_handler.setLevel(logger.level)

    console = logging.StreamHandler(sys.stdout)
    console.setFormatter(json_fmt)
    console.setLevel(logger.level)

    logger.addHandler(file_handler)
    logger.addHandler(console)

    def _excepthook(exc_type, exc, tb):
        logger.critical("uncaught_exception", exc_info=(exc_type, exc, tb), extra={"tag":"uncaught"})
    sys.excepthook = _excepthook

    return logger

logger = build_logger()