import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

class Settings:
    # Telegram API Credentials
    API_ID = int(os.getenv("API_ID", 0))
    API_HASH = os.getenv("API_HASH", "")
    
    # Target Configuration
    TARGET_CHAT_ID = int(os.getenv("TARGET_CHAT_ID", 0))
    
    # Download Configuration
    DOWNLOAD_DIR = Path(os.getenv("DOWNLOAD_DIR", "/downloads"))
    SESSION_PATH = Path(os.getenv("SESSION_PATH", "/session/session"))
    
    # Queue Configuration
    MAX_CONCURRENT_DOWNLOADS = int(os.getenv("MAX_CONCURRENT_DOWNLOADS", 1))
    
    # Cleanup Configuration
    AUTO_CLEAN_PARTIALS = os.getenv("AUTO_CLEAN_PARTIALS", "false").lower() == "true"
    
    # Progress UI Configuration
    PROGRESS_UPDATE_INTERVAL = int(os.getenv("PROGRESS_UPDATE_INTERVAL", 3)) # Seconds
    
    @classmethod
    def validate(cls):
        if not cls.API_ID or not cls.API_HASH:
            raise ValueError("API_ID and API_HASH must be set in environment variables.")
        if not cls.TARGET_CHAT_ID:
            raise ValueError("TARGET_CHAT_ID must be set in environment variables.")
        
        # Ensure directories exist
        cls.DOWNLOAD_DIR.mkdir(parents=True, exist_ok=True)
        cls.SESSION_PATH.parent.mkdir(parents=True, exist_ok=True)

settings = Settings()
