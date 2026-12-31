# Logger da aplicação (loguru): saída colorida em stdout
import sys

from loguru import logger


# Configura loguru: remove handler padrão e adiciona um com timestamp e nível
def setup_logging():
    logger.remove()
    logger.add(
        sys.stdout,
        colorize=True,
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
    )
    return logger


log = setup_logging()
