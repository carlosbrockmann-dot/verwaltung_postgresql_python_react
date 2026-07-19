from pymongo import ASCENDING, MongoClient
from pymongo.collection import Collection
from pymongo.database import Database

from app.config import get_settings

_client: MongoClient | None = None


def get_mongo_client() -> MongoClient:
    global _client
    if _client is None:
        settings = get_settings()
        _client = MongoClient(settings.mongodb_url)
    return _client


def get_mongo_db() -> Database:
    settings = get_settings()
    return get_mongo_client()[settings.mongodb_db]


def get_events_collection() -> Collection:
    collection = get_mongo_db()["events"]
    collection.create_index([("timestamp", ASCENDING)])
    collection.create_index([("event", ASCENDING)])
    return collection


def close_mongo() -> None:
    global _client
    if _client is not None:
        _client.close()
        _client = None
