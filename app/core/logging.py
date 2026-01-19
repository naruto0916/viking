from loguru import logger
import sys

def init_logging(config):
    logger.remove()
    level = config.logging.level.upper()
    file_path = config.logging.file_path

    logger.add(
        file_path,
        level=level,
        rotation="10 MB",
        retention="10 days",
        enqueue=True,
        backtrace=True,
        diagnose=True,
        format="{time:YYYY-MM-DD HH:mm:ss} | {level} | {message}"
    )
    
    logger.add(
        sys.stdout,
        level=level,
        format="<green>{time:HH:mm:ss}</green> | <level>{level}</level> | {message}"
    )
