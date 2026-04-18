from motor.motor_asyncio import AsyncIOMotorClient
from pymongo import ASCENDING, DESCENDING
import os

client = None
db = None


async def connect_db():
    global client, db
    mongo_url = os.getenv("MONGODB_URL", "")
    db_name = os.getenv("DB_NAME", "attendance_db")

    if not mongo_url:
        print("[WARN] MONGODB_URL not set. Add it to Replit Secrets.")
        return

    try:
        client = AsyncIOMotorClient(
            mongo_url,
            serverSelectionTimeoutMS=10000,
            connectTimeoutMS=10000,
            socketTimeoutMS=10000,
            tls=True,
            tlsAllowInvalidCertificates=False,
        )
        db = client[db_name]
        await client.admin.command("ping")
        await db.users.create_index([("username", ASCENDING)], unique=True)
        await db.students.create_index([("student_id", ASCENDING)], unique=True)
        await db.attendance.create_index([("student_id", ASCENDING), ("date", DESCENDING)])
        await db.attendance.create_index([("date", DESCENDING)])
        print(f"[OK] MongoDB connected: {db_name}")
    except Exception as e:
        print(f"[WARN] MongoDB failed: {e}")
        db = None


async def close_db():
    global client
    if client:
        client.close()


def get_db():
    return db
