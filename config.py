import os

BOT_TOKEN = os.getenv("BOT_TOKEN", "")
MONGO_URI = os.getenv("MONGO_URI", "")
DB_NAME = os.getenv("DB_NAME", "tg_shield")
ADMIN_IDS = {int(x.strip()) for x in os.getenv("ADMIN_IDS", "").split(",") if x.strip().isdigit()}


def _required_chat(prefix, button_text):
    """Read one force-join chat: <prefix>_ID for the check, <prefix>_LINK for the button."""
    chat_id = os.getenv(f"{prefix}_ID", "").strip()
    link = os.getenv(f"{prefix}_LINK", "").strip()
    if not chat_id:
        if link:
            raise RuntimeError(f"{prefix}_LINK is set but {prefix}_ID is missing")
        return None
    if not (chat_id.startswith("@") or (chat_id.startswith("-100") and chat_id[1:].isdigit())):
        raise RuntimeError(f"{prefix}_ID must be a numeric ID like -1001234567890 or a public @username")
    if not link:
        if not chat_id.startswith("@"):
            raise RuntimeError(f"{prefix}_LINK is required when {prefix}_ID is numeric")
        link = f"https://t.me/{chat_id[1:]}"
    elif link.startswith("t.me/"):
        link = f"https://{link}"
    if not link.startswith("https://t.me/"):
        raise RuntimeError(f"{prefix}_LINK must look like https://t.me/...")
    return {"id": chat_id, "link": link, "button": button_text}


REQUIRED_CHATS = [
    chat
    for chat in (
        _required_chat("FORCE_JOIN_CHANNEL_1", "Join channel 1"),
        _required_chat("FORCE_JOIN_CHANNEL_2", "Join channel 2"),
        _required_chat("FORCE_JOIN_GROUP", "Join community group"),
    )
    if chat
]
DEVELOPER_USERNAME = os.getenv("DEVELOPER_USERNAME", "").lstrip("@")
BOT_NAME = os.getenv("BOT_NAME", "TG Shield")
