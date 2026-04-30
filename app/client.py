import logging
from telethon import TelegramClient
from app.config import settings

logger = logging.getLogger(__name__)

class TelegramBot:
    def __init__(self):
        self.client = TelegramClient(
            str(settings.SESSION_PATH),
            settings.API_ID,
            settings.API_HASH
        )

    async def start(self):
        logger.info("Starting Telegram Client...")
        await self.client.start()
        me = await self.client.get_me()
        logger.info(f"Logged in as {me.first_name} ({me.id})")

    async def stop(self):
        await self.client.disconnect()
        logger.info("Telegram Client disconnected.")
