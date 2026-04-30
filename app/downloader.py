import os
import time
import asyncio
import logging
from pathlib import Path
from telethon import TelegramClient, utils
from app.config import settings
from app.utils.file_utils import sanitize_filename, check_disk_space
from app.utils.formatters import format_size, format_speed, format_eta

logger = logging.getLogger(__name__)

class ProgressTracker:
    def __init__(self, client: TelegramClient, chat_id: int, filename: str, total_size: int, status_msg=None):
        self.client = client
        self.chat_id = chat_id
        self.filename = filename
        self.total_size = total_size
        self.status_msg = status_msg
        self.start_time = time.time()
        self.last_update_time = 0
        self.last_downloaded = 0

    async def update(self, downloaded: int):
        current_time = time.time()
        # Rate limit updates
        if current_time - self.last_update_time < settings.PROGRESS_UPDATE_INTERVAL:
            return

        elapsed_time = current_time - self.start_time
        speed = downloaded / elapsed_time if elapsed_time > 0 else 0
        percentage = (downloaded / self.total_size) * 100 if self.total_size > 0 else 0
        eta = (self.total_size - downloaded) / speed if speed > 0 else float('inf')

        text = (
            f"Downloading: `{self.filename}`\n"
            f"**{percentage:.1f}%** • {format_size(downloaded)} / {format_size(self.total_size)}\n"
            f"Speed: {format_speed(speed)}\n"
            f"ETA: {format_eta(eta)}"
        )

        try:
            if not self.status_msg:
                self.status_msg = await self.client.send_message(self.chat_id, text)
            else:
                await self.status_msg.edit(text)
            self.last_update_time = current_time
        except Exception as e:
            logger.warning(f"Failed to update progress message: {e}")

class FileDownloader:
    def __init__(self, client: TelegramClient):
        self.client = client

    async def download_message_media(self, message):
        if not message.media:
            return

        # Get metadata
        filename = self._get_filename(message)
        file_size = self._get_file_size(message)
        
        if not filename:
            filename = f"{int(time.time())}_{message.id}.bin"
        
        filename = sanitize_filename(filename)
        final_path = settings.DOWNLOAD_DIR / filename
        part_path = final_path.with_suffix(final_path.suffix + ".part")

        # Skip if already exists
        if final_path.exists():
            logger.info(f"File {filename} already exists. Skipping.")
            return

        # Check disk space
        if not check_disk_space(settings.DOWNLOAD_DIR, file_size):
            error_msg = f"❌ Insufficient disk space for {filename}. Required: {format_size(file_size)}"
            logger.error(error_msg)
            await self.client.send_message(message.chat_id, error_msg)
            return

        # Initialize progress tracker
        tracker = ProgressTracker(self.client, message.chat_id, filename, file_size)
        await tracker.update(0)

        # Resume support
        offset = 0
        if part_path.exists():
            offset = part_path.stat().st_size
            logger.info(f"Resuming {filename} from {format_size(offset)}")
            # If part file is already finished somehow (shouldn't happen with .part logic)
            if offset >= file_size:
                os.rename(part_path, final_path)
                await self.client.send_message(message.chat_id, f"✅ Completed: `{filename}`")
                return

        try:
            with open(part_path, "ab" if offset > 0 else "wb") as f:
                async for chunk in self.client.iter_download(message.media, offset=offset):
                    f.write(chunk)
                    offset += len(chunk)
                    await tracker.update(offset)

            # Finalize
            os.rename(part_path, final_path)
            success_text = f"✅ Completed: `{filename}`"
            if tracker.status_msg:
                await tracker.status_msg.edit(success_text)
            else:
                await self.client.send_message(message.chat_id, success_text)
            logger.info(f"Successfully downloaded {filename}")

        except Exception as e:
            logger.exception(f"Error downloading {filename}: {e}")
            failure_text = f"❌ Failed: `{filename}`\nError: {str(e)}"
            if tracker.status_msg:
                await tracker.status_msg.edit(failure_text)
            else:
                await self.client.send_message(message.chat_id, failure_text)

    def _get_filename(self, message):
        if message.file and message.file.name:
            return message.file.name
        # Fallback to display name or other attributes
        return utils.get_display_name(message.media) if message.media else None

    def _get_file_size(self, message):
        return message.file.size if message.file else 0
