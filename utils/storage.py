import json
import os
from models.user import User

DATA_FILE = os.path.join(os.path.dirname(__file__), "..", "data", "db.json")


def load_users() -> list[User]:
    try:
        with open(DATA_FILE, "r") as f:
            raw = json.load(f)
        return [User.from_dict(u) for u in raw]
    except (FileNotFoundError, json.JSONDecodeError):
        return []


def save_users(users: list[User]):
    os.makedirs(os.path.dirname(DATA_FILE), exist_ok=True)
    with open(DATA_FILE, "w") as f:
        json.dump([u.to_dict() for u in users], f, indent=2)


def find_user(users: list[User], name: str) -> User | None:
    return next((u for u in users if u.name.lower() == name.lower()), None)
