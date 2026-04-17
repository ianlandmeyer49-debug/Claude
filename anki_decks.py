import json
import urllib.request

ANKI_CONNECT_URL = "http://localhost:8765"


def anki_request(action, **params):
    payload = json.dumps({"action": action, "version": 6, "params": params}).encode()
    with urllib.request.urlopen(
        urllib.request.Request(ANKI_CONNECT_URL, payload)
    ) as response:
        result = json.loads(response.read())
    if result.get("error"):
        raise RuntimeError(result["error"])
    return result["result"]


def get_deck_stats(deck_names):
    deck_ids = anki_request("getDeckNamesAndIds")
    ids = [deck_ids[name] for name in deck_names if name in deck_ids]
    if not ids:
        return {}
    return anki_request("getDeckStats", decks=ids)


def show_anki_decks():
    decks = anki_request("deckNames")
    if not decks:
        print("Keine Decks gefunden.")
        return

    stats = get_deck_stats(decks)
    deck_ids = anki_request("getDeckNamesAndIds")

    print(f"{'Deck-Name':<40} {'Neu':>6} {'Lernen':>8} {'Fällig':>8} {'Gesamt':>8}")
    print("-" * 74)

    for name in sorted(decks):
        deck_id = str(deck_ids.get(name, ""))
        s = stats.get(deck_id, {})
        new = s.get("new_count", 0)
        learn = s.get("learn_count", 0)
        due = s.get("review_count", 0)
        total = s.get("total_in_deck", 0)
        print(f"{name:<40} {new:>6} {learn:>8} {due:>8} {total:>8}")


if __name__ == "__main__":
    show_anki_decks()
