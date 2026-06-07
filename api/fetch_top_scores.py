import json
import os
from datetime import datetime, timezone
from ossapi import Ossapi
from dotenv import load_dotenv

load_dotenv()

CACHE_DIR = "cache"
os.makedirs(CACHE_DIR, exist_ok=True)

CLIENT_ID = os.getenv("OSU_CLIENT_ID")
CLIENT_SECRET = os.getenv("OSU_CLIENT_SECRET")

api = Ossapi(CLIENT_ID, CLIENT_SECRET)


def utc_now():
    return datetime.now(timezone.utc).isoformat()


def get_cache_path(username):
    return os.path.join(CACHE_DIR, f"{username}.json")


def load_cache(username):
    path = get_cache_path(username)
    if not os.path.exists(path):
        return None

    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def save_cache(username, data):
    path = get_cache_path(username)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def fetch_top_scores(username, force=False):
    cache = load_cache(username)

    # daily cache
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    if cache and not force and cache.get("date") == today:
        return cache.get("scores", [])

    try:
        user = api.user(username)
        if not user:
            print(f"[ERROR] user not found: {username}")
            return []

        scores = api.user_scores(user.id, "best", mode="osu", limit=100)

        simplified = []

        for s in scores:
            b = s.beatmap

            simplified.append({
                "beatmap_id": b.id,
                "beatmap_name": s.beatmapset.title,
                "beatmap_difficulty": b.version,
                "mods": [m.acronym for m in (s.mods or [])],
                "pp": s.pp
            })

        data = {
            "date": today,
            "fetched_at": utc_now(),
            "scores": simplified
        }

        save_cache(username, data)
        return simplified

    except Exception as e:
        print(f"[ERROR] {username}: {e}")
        return []