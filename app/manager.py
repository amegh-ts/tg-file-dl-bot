import asyncio
import logging
import os
from telethon import events
from app.config import settings
from app.downloader import FileDownloader

logger = logging.getLogger(__name__)

class DownloadManager:
    def __init__(self, client):
        self.client = client
        self.queue = asyncio.Queue()
        self.downloader = FileDownloader(client)
        self.worker_task = None

    async def start(self):
        """Starts the worker and sets up event handlers."""
        # Startup Cleanup
        self._handle_startup_partials()
        
        # Start worker
        self.worker_task = asyncio.create_task(self._worker())
        
        # Register handler
        @self.client.on(events.NewMessage(chats=settings.TARGET_CHAT_ID))
        async def handler(event):
            if event.message.media:
                logger.info(f"Adding message {event.message.id} to queue.")
                await self.queue.put(event.message)

        logger.info(f"Monitoring chat {settings.TARGET_CHAT_ID}...")

    async def stop(self):
        if self.worker_task:
            self.worker_task.cancel()
            try:
                await self.worker_task
            except asyncio.CancelledError:
                pass

    async def _worker(self):
        logger.info("Download worker started.")
        while True:
            message = await self.queue.get()
            try:
                logger.info(f"Processing download for message {message.id}")
                await self.downloader.download_message_media(message)
            except Exception as e:
                logger.exception(f"Worker encountered an error: {e}")
            finally:
                self.queue.task_done()

    def _handle_startup_partials(self):
        """Checks for .part files on startup."""
        part_files = list(settings.DOWNLOAD_DIR.glob("*.part"))
        if not part_files:
            return

        if settings.AUTO_CLEAN_PARTIALS:
            logger.info(f"Cleaning up {len(part_files)} partial downloads.")
            for f in part_files:
                f.unlink()
        else:
            logger.info(f"Found {len(part_files)} partial downloads. They will be resumed when the file is sent again or if logic is added to auto-resume.")
            # Note: For simplicity, resume happens when the message is processed. 
            # If we wanted to auto-resume everything on startup, we'd need to find the messages again.
            # Given the requirements, we'll wait for new messages or user can trigger.
