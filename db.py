from motor.motor_asyncio import AsyncIOMotorClient
from config import MONGO_URI, DB_NAME

if not MONGO_URI:
    raise RuntimeError("MONGO_URI is missing. Set it in your Heroku config vars.")

_client = AsyncIOMotorClient(MONGO_URI)
db = _client[DB_NAME]
users = db["users"]
accounts = db["account_labels"]
events = db["security_events"]

async def ensure_indexes():
    await users.create_index("telegram_id", unique=True)
    await accounts.create_index([("owner_id", 1), ("label", 1)], unique=True)
    await events.create_index([("owner_id", 1), ("created_at", -1)])
