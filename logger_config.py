"""Logger setup"""
import logging
import sys
from config import LOG_LEVEL

logger = logging.getLogger("selvole")
logger.setLevel(LOG_LEVEL)

handler = logging.StreamHandler(sys.stdout)
formatter = logging.Formatter(
    "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
handler.setFormatter(formatter)
logger.addHandler(handler)
