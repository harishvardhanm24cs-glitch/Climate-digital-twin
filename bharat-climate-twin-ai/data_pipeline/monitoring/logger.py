import os
import logging
from logging.handlers import RotatingFileHandler

def setup_logger(log_file: str = "logs/pipeline.log", log_level: int = logging.INFO) -> logging.Logger:
    """
    Sets up a rotating file logger and a stream handler for console output.
    """
    # Create the directory for logs if it does not exist
    log_dir = os.path.dirname(log_file)
    if log_dir and not os.path.exists(log_dir):
        os.makedirs(log_dir, exist_ok=True)
        
    logger = logging.getLogger("climate_data_pipeline")
    logger.setLevel(log_level)
    
    # Avoid duplicate handlers if logger is already set up
    if not logger.handlers:
        formatter = logging.Formatter(
            "[%(asctime)s] [%(levelname)s] [%(module)s:%(lineno)d]: %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S"
        )
        
        # 1. Console Handler
        console_handler = logging.StreamHandler()
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)
        
        # 2. Rotating File Handler (Max 5MB per log file, backups = 3)
        file_handler = RotatingFileHandler(
            log_file, maxBytes=5 * 1024 * 1024, backupCount=3, encoding="utf-8"
        )
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
        
    return logger
