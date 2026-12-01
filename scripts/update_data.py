#!/usr/bin/env python3
"""
YouTube Masters - mise à jour des données.

Lit channels.json (la liste des chaînes), interroge l'API YouTube Data v3 pour obtenir
le nombre d'abonnés et l'avatar de chaque chaîne, puis écrit :
  - cards.js        les cartes (triées par abonnés) lues par le jeu
  - photos/<nom>.jpg  l'avatar de chaque chaîne

Utilisation :
  set YOUTUBE_API_KEY=ta_cle        (ou variable d'environnement / secret GitHub)
  python scripts/update_data.py             mise à jour complète
  python scripts/update_data.py --force     retélécharge aussi les photos déjà présentes
  python scripts/update_data.py --offline   régénère cards.js avec les estimations de channels.json
                                            (sans clé, sans réseau)

Dans channels.json, chaque chaîne peut avoir un champ "id" (ID de chaîne UC...) pour
forcer la bonne chaîne si la recherche par @handle / nom se trompe.
"""
import datetime
import json
import os
import pathlib
import re
import sys
import time
import unicodedata

ROOT = pathlib.Path(__file__).resolve().parent.parent
CHANNELS = ROOT / "channels.json"
CARDS_JS = ROOT / "cards.js"
PHOTOS = ROOT / "photos"
API = "https://www.googleapis.com/youtube/v3"
YOUTUBE_API_KEY=AIzaSyBKHqDylNDAjJjymWTTw-6_u-kbelIr1fk

FORCE = "--force" in sys.argv
OFFLINE = "--offline" in sys.argv


def slug(name: str) -> str:
    """Même règle que dans le jeu (JavaScript) : nom du fichier photo."""
    n = unicodedata.normalize("NFD", name)
    n = "".join(c for c in n if not unicodedata.combining(c)).lower()
    return re.sub(r"[^a-z0-9]+", "-", n).strip("-")


def write_cards(cards, source):
    cards.sort(key=lambda c: -c["subs"])
    payload = {
        "updated": datetime.date.today().isoformat(),
        "source": source,
        "cards": cards,
    }
    CARDS_JS.write_text(
        "window.CARDS_DATA = " + json.dumps(payload, ensure_ascii=False, indent=1) + ";\n",
        encoding="utf-8",
    )
    print(f"cards.js écrit : {len(cards)} cartes ({source}).")


def offline(channels):
    cards = [
        {"n": c["n"], "h": c.get("h", ""), "cat": c["c"], "subs": int(c["s"] * 1_000_000), "est": True}
        for c in channels
    ]
    write_cards(cards, "estimation")


def main():
    channels = json.loads(CHANNELS.read_text(encoding="utf-8"))

    if OFFLINE:
        offline(channels)
        return

    key = os.environ.get("YOUTUBE_API_KEY", "").strip()
    if not key:
        print("Pas de clé YOUTUBE_API_KEY : mise à jour ignorée (cards.js inchangé).")
        print("Astuce : --offline régénère cards.js à partir des estimations.")
        return

    import requests  # importé ici pour que --offline marche sans le module

    S = requests.Session()
    PHOTOS.mkdir(exist_ok=True)

    def call(endpoint, **params):
        params["key"] = key
        r = S.get(f"{API}/{endpoint}", params=params, timeout=25)
        if r.status_code == 403:
            raise SystemExit("Quota ou clé refusés par l'API YouTube : " + r.text[:300])
        r.raise_for_status()
        return r.json()

    def by_id(cid):
        items = call("channels", part="snippet,statistics", id=cid).get("items", [])
        return items[0] if items else None

    def by_handle(h):
        h = h if h.startswith("@") else "@" + h
        items = call("channels", part="snippet,statistics", forHandle=h).get("items", [])
        return items[0] if items else None

    def by_search(name):
        res = call("search", part="snippet", type="channel", q=name, maxResults=1).get("items", [])
        return by_id(res[0]["snippet"]["channelId"]) if res else None

    cards, found, guessed, missing = [], 0, [], []
    for ch in channels:
        name, handle = ch["n"], ch.get("h", "")
        item, how = None, ""
        try:
            if ch.get("id"):
                item, how = by_id(ch["id"]), "id"
            if not item and handle:
                item, how = by_handle(handle), "handle"
            if not item:
                item, how = by_search(name), "recherche"
        except SystemExit:
            raise
        except Exception as e:
            print(f"  !!  {name}: erreur {e}")

        est = int(ch["s"] * 1_000_000)
        card = {"n": name, "h": handle, "cat": ch["c"], "subs": est, "est": True}

        if item:
            st = item.get("statistics", {})
            if not st.get("hiddenSubscriberCount") and st.get("subscriberCount"):
                card["subs"], card["est"] = int(st["subscriberCount"]), False
            custom = item["snippet"].get("customUrl", "")
            if custom:
                card["h"] = custom if custom.startswith("@") else "@" + custom
            card["id"] = item["id"]
            title = item["snippet"]["title"]
            found += 1
            if how == "recherche":
                guessed.append((name, title))

            dest = PHOTOS / f"{slug(name)}.jpg"
            if FORCE or not dest.exists() or dest.stat().st_size < 500:
                th = item["snippet"]["thumbnails"]
                url = (th.get("medium") or th.get("high") or th.get("default"))["url"]
                try:
                    img = S.get(url, timeout=25)
                    if img.status_code == 200 and len(img.content) > 500:
                        dest.write_bytes(img.content)
                except Exception as e:
                    print(f"  !!  {name}: photo non téléchargée ({e})")
            print(f"  OK  {name:<26} {card['subs']:>12,} abos  [{how}] « {title} »".replace(",", " "))
        else:
            missing.append(name)
            print(f"  --  {name:<26} introuvable (estimation conservée)")
        cards.append(card)
        time.sleep(0.05)

    write_cards(cards, "youtube-api")
    print(f"\n{found}/{len(channels)} chaînes trouvées.")
    if guessed:
        print("\nTrouvées par RECHERCHE (à vérifier, ajoute \"id\" dans channels.json si mauvaise) :")
        for n, t in guessed:
            print(f"  - {n}  ->  {t}")
    if missing:
        print("\nIntrouvables : " + ", ".join(missing))


if __name__ == "__main__":
    main()
