from flask import Flask, redirect, render_template, request, Response
import json
from pathlib import Path

from services.aggregator import load_rows

app = Flask(__name__)

# -----------------------------
# downloaded storage
# -----------------------------

DOWNLOADED_FILE = Path("cache/downloaded.json")


def load_downloaded():
    if not DOWNLOADED_FILE.exists():
        return set()

    try:
        with open(DOWNLOADED_FILE, "r", encoding="utf-8") as f:
            return set(json.load(f))
    except Exception:
        return set()


def save_downloaded(downloaded_set):
    DOWNLOADED_FILE.parent.mkdir(parents=True, exist_ok=True)

    with open(DOWNLOADED_FILE, "w", encoding="utf-8") as f:
        json.dump(sorted(list(downloaded_set)), f, indent=2)


# -----------------------------
# pp filter
# -----------------------------

def apply_pp_filter(rows, target, tolerance):
    if target is None:
        return rows

    filtered = []

    for row in rows:
        has_match = any(
            abs(s["pp"] - target) <= tolerance
            for s in row["scores"]
        )

        if has_match:
            filtered.append(row)

    return filtered


# -----------------------------
# main page
# -----------------------------

@app.route("/")
def index():
    pp = request.args.get("pp", type=float)
    tolerance = request.args.get("tol", type=float) or 25

    search = request.args.get("q", "").lower()
    mod_filter = request.args.get("mod", "").upper()
    min_players = request.args.get("min_players", type=int, default=1)
    sort = request.args.get("sort", "count")

    rows = load_rows()
    rows = apply_pp_filter(rows, pp, tolerance)

    if search:
        rows = [r for r in rows if search in r["beatmap"].lower()]

    if mod_filter:
        rows = [r for r in rows if mod_filter in r["mods"]]

    rows = [r for r in rows if r["count"] >= min_players]

    if sort == "count":
        rows.sort(key=lambda x: x["count"], reverse=True)
    elif sort == "max_pp":
        rows.sort(key=lambda x: x["max_pp"], reverse=True)
    elif sort == "range":
        rows.sort(key=lambda x: x["max_pp"] - x["min_pp"], reverse=True)

    return render_template(
        "index.html",
        rows=rows,
        pp=pp,
        search=search,
        mod_filter=mod_filter,
        min_players=min_players,
        sort=sort
    )


# -----------------------------
# delete = mark as done
# -----------------------------

@app.route("/delete/<beatmap_id>", methods=["POST"])
def delete(beatmap_id):
    downloaded = load_downloaded()
    downloaded.add(str(beatmap_id))
    save_downloaded(downloaded)
    return "", 204


# -----------------------------
# links page
# -----------------------------

@app.route("/links")
def links():
    rows = load_rows()
    downloaded = load_downloaded()

    seen = set()
    output = []
    counter = 0

    for row in rows:
        beatmap_id = str(row["beatmap_id"])

        if beatmap_id in seen:
            continue
        if beatmap_id in downloaded:
            continue

        counter += 1
        seen.add(beatmap_id)

        output.append(f"""
<div style="margin:4px 0;">
    <a href="https://osu.ppy.sh/b/{beatmap_id}" target="_blank">
        {row["beatmap"]} [{row["beatmap_difficulty"]}]
    </a>

    <form action="/delete/{beatmap_id}" method="post"
          style="display:inline;">
        <button type="submit"
                style="color:red; margin-left:10px; background:none; border:none; cursor:pointer;">
            ✖
        </button>
    </form>
</div>
""")

    output.insert(0, f"<h2>Links ({counter} remaining)</h2>")
    html = "<html><body>" + "".join(output) + "</body></html>"
    return Response(html, mimetype="text/html")


if __name__ == "__main__":
    app.run(debug=True)