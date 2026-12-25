import os

BOT_TOKEN = os.getenv("BOT_TOKEN", "")
MONGO_URI = os.getenv("MONGO_URI", "")
DB_NAME = os.getenv("DB_NAME", "tg_shield")
ADMIN_IDS = {int(x.strip()) for x in os.getenv("ADMIN_IDS", "").split(",") if x.strip().isdigit()}

# Use channel usernames (for example, @mychannel) or numeric chat IDs.
FORCE_JOIN = [
    x.strip() for x in os.getenv("FORCE_JOIN", "").split(",") if x.strip()
]
FORCE_JOIN_GROUP = os.getenv("FORCE_JOIN_GROUP", "").strip()
DEVELOPER_USERNAME = os.getenv("DEVELOPER_USERNAME", "").lstrip("@")
BOT_NAME = os.getenv("BOT_NAME", "TG Shield")
