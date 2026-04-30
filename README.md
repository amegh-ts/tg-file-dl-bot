# Telegram MTProto Downloader (Userbot)

A production-grade, Dockerized Python application that uses Telethon to automatically download files from a specific Telegram channel. Designed for reliability, resume support, and low resource usage (Raspberry Pi compatible).

## 🚀 Features

- **MTProto Power**: Uses Userbot API (Telethon) to handle large files (4GB+).
- **Resume Support**: Automatically resumes interrupted downloads using `.part` files.
- **Progress UI**: Rich Telegram message updates with percentage, speed, and ETA.
- **Sequential Queue**: FIFO processing to ensure stability and low RAM usage.
- **Dockerized**: Easy deployment with Docker and Docker Compose.
- **Production Safe**: Atomic writes, disk space checks, and filename sanitization.

---

## 🛠 Setup & Installation

### 1. Prerequisites
- [Docker](https://docs.docker.com/get-docker/) and [Docker Compose](https://docs.docker.com/compose/install/) installed.
- Telegram `API_ID` and `API_HASH` (Get them from [my.telegram.org](https://my.telegram.org)).

### 2. Configuration
Copy the template environment file and fill in your details:
```bash
cp .env.example .env
```
Edit `.env` and set:
- `API_ID` & `API_HASH`: Your Telegram credentials.
- `TARGET_CHAT_ID`: The numeric ID of the channel to monitor.

---

## 🔑 First-Time Authentication

Because this is a Userbot, you must verify your account once.

1.  **Run the container interactively**:
    ```bash
    docker-compose run --service-ports downloader
    ```
2.  **Follow the prompts**: Enter your phone number, OTP, and 2FA password (if applicable).
3.  **Verify Session**: Once "Bot is running" appears, the session is saved in `./session/session.session`.
4.  **Exit**: Press `Ctrl+C`.

---

## 📟 Usage Commands

### Start in Background
```bash
docker-compose up -d
```

### View Logs
```bash
docker-compose logs -f
```

### Stop the Downloader
```bash
docker-compose stop
```

### Completely Remove Containers
```bash
docker-compose down
```

---

## 📂 Directory Structure
- `/downloads`: All completed files and `.part` files are stored here.
- `/session`: Stores your Telegram session file (keep this secure!).

## ⚙️ Configuration Options (ENV)
| Variable | Description | Default |
| :--- | :--- | :--- |
| `API_ID` | Telegram API ID | Required |
| `API_HASH` | Telegram API Hash | Required |
| `TARGET_CHAT_ID` | Chat ID to monitor | Required |
| `DOWNLOAD_DIR` | Path to save files | `/downloads` |
| `AUTO_CLEAN_PARTIALS` | Delete `.part` files on startup | `false` |
| `PROGRESS_INTERVAL` | Seconds between progress edits | `3` |

## ⚠️ Important Notes
- **Target Chat ID**: To find the numeric ID of a channel, you can forward a message to `@userinfobot` or use a client like Telegram Desktop (look at the URL in private channels).
- **Permissions**: Ensure the `./downloads` and `./session` folders on your host have write permissions for the Docker user.
