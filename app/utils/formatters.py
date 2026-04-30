import time

def format_size(size_bytes: int) -> str:
    """Formats bytes into a human-readable string."""
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if size_bytes < 1024.0:
            return f"{size_bytes:.2f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.2f} PB"

def format_speed(bytes_per_second: float) -> str:
    """Formats bytes per second into a human-readable string."""
    return f"{format_size(int(bytes_per_second))}/s"

def format_eta(seconds: float) -> str:
    """Formats seconds into a human-readable ETA string."""
    if seconds == float('inf'):
        return "N/A"
    
    minutes, seconds = divmod(int(seconds), 60)
    hours, minutes = divmod(minutes, 60)
    
    if hours > 0:
        return f"{hours}h {minutes}m {seconds}s"
    elif minutes > 0:
        return f"{minutes}m {seconds}s"
    else:
        return f"{seconds}s"
