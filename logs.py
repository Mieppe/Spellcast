import logging
from pathlib import Path
import inspect
import sys

# Overwrite level names to have camelcase levels for all levels but critical
logging.addLevelName(logging.DEBUG, "Debug")
logging.addLevelName(logging.INFO, "Info")
logging.addLevelName(logging.WARNING, "Warning")
logging.addLevelName(logging.ERROR, "Error")

LEVEL_NAMES = {
    "debug": logging.DEBUG,
    "info": logging.INFO,
    "warning": logging.WARNING,
    "error": logging.ERROR,
    "critical": logging.CRITICAL,
}

# TODO : enable log file rotation to prevent exceding a given size


class CustomFormatter(logging.Formatter):

    def __init__(self, type_file: bool = False) -> None:
        reset = "\033[0m"
        cyan = "\033[96m"
        green = "\033[92m"
        yellow = "\033[93m"
        red = "\033[91m"
        bold_red = "\033[1;91m"
        format = "[%(asctime)s.%(msecs)03d] [%(levelname)s] [%(contextName)s][%(funcName)s] %(message)s"
        if type_file:
            format = "%(asctime)s.%(msecs)03d | %(levelname)-8s | %(name)s | %(message)s"

        self.FORMATS = {
            logging.DEBUG: cyan + format + reset,
            logging.INFO: green + format + reset,
            logging.WARNING: yellow + format + reset,
            logging.ERROR: red + format + reset,
            logging.CRITICAL: bold_red + format + reset,
        }

    def format(self, record):
        log_fmt = self.FORMATS.get(record.levelno)
        formatter = logging.Formatter(
            fmt=log_fmt,
            datefmt="%Y-%m-%d %H:%M:%S",
        )
        return formatter.format(record)


class ContextNameFilter(logging.Filter):

    def filter(self, record) -> bool:
        if not hasattr(record, "contextName"):
            record.contextName = record.module

        return True


def create_logger(
    name: str,
    log_file: str | None,
    console_level: int,
    file_level: int,
) -> logging.Logger:
    logger = logging.getLogger(name)
    logger.setLevel(logging.DEBUG)

    if logger.handlers:
        return logger

    # Handler console
    console_handler = logging.StreamHandler()
    console_handler.setLevel(console_level)
    console_handler.setFormatter(CustomFormatter(False))
    console_handler.addFilter(ContextNameFilter())
    logger.addHandler(console_handler)

    # Handler fichier (optionnel)
    if log_file is not None:
        Path(log_file).parent.mkdir(parents=True, exist_ok=True)

        file_handler = logging.FileHandler(log_file, encoding="utf-8")
        file_handler.setLevel(file_level)
        file_handler.setFormatter(CustomFormatter(True))
        file_handler.addFilter(ContextNameFilter())
        logger.addHandler(file_handler)

    return logger


_logger: logging.Logger | None = None


def _get_logger() -> logging.Logger:
    if _logger is None:
        raise RuntimeError("Logger non configuré")
    return _logger


def _get_class_name() -> str | None:
    frame = inspect.currentframe()

    try:
        frame = frame.f_back

        while frame:
            if "self" in frame.f_locals:
                return frame.f_locals["self"].__class__.__name__

            frame = frame.f_back

    finally:
        del frame

    return None


def _log(level, msg, *args, **kwargs):
    extra = kwargs.setdefault("extra", {})

    class_name = _get_class_name()
    if class_name:
        extra["contextName"] = class_name

    _get_logger().log(
        level,
        msg,
        *args,
        stacklevel=3,
        **kwargs,
    )


def configure_logger(
    name: str,
    log_file: str | None = None,
    console_level: str = "info",
    file_level: str = "debug",
) -> None:
    global _logger
    _logger = create_logger(
        name, log_file, LEVEL_NAMES[console_level], LEVEL_NAMES[file_level]
    )


def logDebug(msg: str, *args, **kwargs):
    _log(logging.DEBUG, msg, *args, **kwargs)


def logInfo(msg: str, *args, **kwargs):
    _log(logging.INFO, msg, *args, **kwargs)


def logWarning(msg: str, *args, **kwargs):
    _log(logging.WARNING, msg, *args, **kwargs)


def logError(msg: str, *args, **kwargs):
    _log(logging.ERROR, msg, *args, **kwargs)


def logCritical(msg: str, *args, **kwargs):
    _log(logging.CRITICAL, msg, *args, **kwargs)
