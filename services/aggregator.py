import json
from collections import defaultdict
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
CACHE_DIR = BASE_DIR / "cache"


def normalize_mods(mods):
    if not isinstance(mods, list):
        mods = []

    cleaned = []

    for m in mods:
        if m in {"NF", "SO", "CL", "SD"}:
            continue
        if m == "NC":
            cleaned.append("DT")
        else:
            cleaned.append(m)

    cleaned = sorted(set(cleaned))
    return "".join(cleaned) if cleaned else "NM"


def safe_extract_scores(data):
    """
    Supports both formats:
    1) {"scores": [...]}
    2) [...]
    """
    if isinstance(data, dict):
        return data.get("scores", [])

    if isinstance(data, list):
        return data

    return []


def load_rows():
    grouped = defaultdict(list)

    if not CACHE_DIR.exists():
        return []

    for file in CACHE_DIR.glob("*.json"):
        player = file.stem

        try:
            with open(file, "r", encoding="utf-8") as f:
                data = json.load(f)

            scores = safe_extract_scores(data)

            for score in scores:
                if not isinstance(score, dict):
                    continue

                beatmap_id = score.get("beatmap_id")
                beatmap_name = score.get("beatmap_name", "Unknown")
                beatmap_diff = score.get("beatmap_difficulty", "Unknown")

                mods = normalize_mods(score.get("mods", []))

                try:
                    pp = float(score.get("pp", 0))
                except:
                    pp = 0

                key = (beatmap_id, beatmap_name, beatmap_diff, mods)

                grouped[key].append({
                    "player": player,
                    "pp": pp
                })

        except Exception as e:
            print(f"Failed reading {file.name}: {e}")

    rows = []

    for (bid, name, diff, mods), plays in grouped.items():
        if not plays:
            continue

        pps = [p["pp"] for p in plays]

        rows.append({
            "beatmap_id": bid,
            "beatmap": name,
            "beatmap_difficulty": diff,
            "mods": mods,
            "count": len(plays),
            "min_pp": min(pps),
            "max_pp": max(pps),
            "scores": sorted(plays, key=lambda x: x["pp"], reverse=True),
            "link": f"https://osu.ppy.sh/b/{bid}"
        })

    rows.sort(key=lambda x: x["beatmap"])
    return rows