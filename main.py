import asyncio
import logging
import signal
import sys
from app.config import settings
from app.client import TelegramBot
from app.manager import DownloadManager

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger("main")

async def main():
    # Validate configuration
    try:
        settings.validate()
    except ValueError as e:
        logger.error(f"Configuration error: {e}")
        sys.exit(1)

    bot = TelegramBot()
    manager = DownloadManager(bot.client)

    async def shutdown():
        logger.info("Shutdown signal received...")
        await manager.stop()
        await bot.stop()
        logger.info("Clean shutdown complete.")
        loop = asyncio.get_running_loop()
        # For Python 3.7+
        tasks = [t for t in asyncio.all_tasks() if t is not asyncio.current_task()]
        [task.cancel() for task in tasks]
        await asyncio.gather(*tasks, return_exceptions=True)
        loop.stop()

    # Setup signal handlers for graceful shutdown
    loop = asyncio.get_running_loop()
    for sig in (signal.SIGINT, signal.SIGTERM):
        loop.add_signal_handler(sig, lambda: asyncio.create_task(shutdown()))

    try:
        await bot.start()
        await manager.start()
        
        logger.info("Bot is running. Press Ctrl+C to stop.")
        # Keep the bot running
        await bot.client.run_until_disconnected()
    except Exception as e:
        logger.exception(f"Unexpected error: {e}")
    finally:
        await shutdown()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
