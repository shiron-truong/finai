import os
import secrets
import hashlib
from datetime import datetime

from bson import ObjectId
from pymongo import MongoClient


def get_mongo_client() -> MongoClient:
    mongo_url = os.environ.get("SUPERDESK_MONGO_URL", "mongodb://localhost:27017/superdesk")
    if "/" not in mongo_url.split("://", 1)[-1]:
        mongo_url += "/superdesk"
    return MongoClient(mongo_url)


def generate_password_hash(password: str, iterations: int = 260000) -> str:
    salt = secrets.token_hex(16)
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), iterations)
    return f"pbkdf2:sha256:{iterations}${salt}${dk.hex()}"


def ensure_admin(email: str, password: str):
    client = get_mongo_client()
    db = client.get_default_database()
    users = db["users"]
    roles = db.get_collection("roles")

    role = roles.find_one({"name": {"$in": ["Administrator", "admin", "Admin"]}})
    role_id = role["_id"] if role else None

    existing = users.find_one({"email": email})
    password_hash = generate_password_hash(password)

    if existing:
        update = {
            "password": password_hash,
            "is_active": True,
            "needs_activation": False,
            "is_enabled": True,
            "locked_until": None,
            "user_type": existing.get("user_type", "administrator"),
            "display_name": existing.get("display_name") or "Balance Admin",
            "first_name": existing.get("first_name") or "Balance",
            "last_name": existing.get("last_name") or "Admin",
        }
        if role_id:
            update["role"] = role_id
        else:
            update.setdefault("role", existing.get("role", "administrator"))
        users.update_one({"_id": existing["_id"]}, {"$set": update})
        print(f"[INFO] Updated admin user {email}")
        return

    user_doc = {
        "_id": ObjectId(),
        "email": email,
        "username": email,
        "display_name": "Balance Admin",
        "first_name": "Balance",
        "last_name": "Admin",
        "password": password_hash,
        "role": role_id or "administrator",
        "user_type": "administrator",
        "needs_activation": False,
        "is_active": True,
        "is_enabled": True,
        "locked_until": None,
        "sign_off": "Balance Admin",
        "created": datetime.utcnow(),
        "updated": datetime.utcnow(),
        "profile": {
            "language": "vi",
        },
    }

    users.insert_one(user_doc)
    print(f"[INFO] Created admin user {email}")


if __name__ == "__main__":
    email = os.environ.get("BALANCE_ADMIN_EMAIL", "admin@balance.vn")
    password = os.environ.get("BALANCE_ADMIN_PASSWORD", "Balance2025!")
    ensure_admin(email, password)



