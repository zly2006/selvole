"""
Telegram AI Code Assistant - Main Entry Point
帮助用户通过自然语言对 zhihu-plus-plus 进行自动化代码修改
"""
import sys
import asyncio
from bot import main as bot_main
from logger_config import logger


def main():
    """Entry point"""
    logger.info("=" * 60)
    logger.info("Telegram AI Code Assistant - Starting")
    logger.info("=" * 60)
    
    try:
        asyncio.run(bot_main())
    except KeyboardInterrupt:
        logger.info("\n" + "=" * 60)
        logger.info("Bot Shutdown")
        logger.info("=" * 60)
        sys.exit(0)
    except Exception as e:
        logger.error(f"Fatal error: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
