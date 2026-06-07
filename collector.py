import time
from api.fetch_top_scores import fetch_top_scores
from player_list import playerList

REQUEST_DELAY = 0.05


def fetch_all_players():
    results = {}

    total = len(playerList)

    for i, player in enumerate(playerList, start=1):
        print(f"[{i}/{total}] Fetching {player}")

        scores = fetch_top_scores(player)

        results[player] = scores

        print(f"Saved {player} ({len(scores)} scores)")

        #time.sleep(REQUEST_DELAY)

    return results


if __name__ == "__main__":
    print(f"About to fetch {len(playerList)} users.")

    confirm = input("Type YES to continue: ")
    if confirm != "YES":
        print("Cancelled.")
        exit()

    data = fetch_all_players()

    print("Done.")