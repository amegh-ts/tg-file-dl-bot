import re
import shutil
from pathlib import Path

def sanitize_filename(name: str) -> str:
    """Removes invalid characters from a filename."""
    if not name:
        return ""
    # Remove characters that are not allowed in filenames
    name = re.sub(r'[\\/*?:"<>|]', "", name)
    # Remove leading/trailing spaces and dots
    name = name.strip(" .")
    return name

def check_disk_space(path: Path, required_bytes: int) -> bool:
    """Checks if there is enough free space on the disk."""
    total, used, free = shutil.disk_usage(path.anchor)
    return free > required_bytes
