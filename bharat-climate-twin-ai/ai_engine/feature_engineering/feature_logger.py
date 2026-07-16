import os
import logging

def get_feature_logger(name: str = "feature_engineering") -> logging.Logger:
    """
    Configures and returns a production structured logger for the Feature Engineering Engine.
    Writes execution logs to logs/feature_engineering.log and console stream.
    """
    logger = logging.getLogger(name)
    logger.setLevel(logging.INFO)

    if not logger.handlers:
        log_dir = os.path.abspath("logs")
        os.makedirs(log_dir, exist_ok=True)
        log_file = os.path.join(log_dir, "feature_engineering.log")

        formatter = logging.Formatter(
            "[%(asctime)s] [%(levelname)s] [%(name)s] %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S"
        )

        file_handler = logging.FileHandler(log_file, encoding="utf-8")
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

        stream_handler = logging.StreamHandler()
        stream_handler.setFormatter(formatter)
        logger.addHandler(stream_handler)

    return logger
