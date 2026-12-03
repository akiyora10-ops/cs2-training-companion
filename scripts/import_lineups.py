"""Import real CS2 lineup positions from the CSAFAP annotation export.

The source data is Valve's own grenade annotation data, converted to JSON by
`moodiness/cs2-nades-helper`. We download it at build time only; the app itself
stays fully offline. Run this script from the project root:

    python scripts/import_lineups.py
"""

from __future__ import annotations

import json
import re
import urllib.request
from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import quote_plus

SOURCE_URL = (
    "https://raw.githubusercontent.com/moodiness/cs2-nades-helper/"
    "main/out/default/nades.json"
)

MAPS = {
    "de_ancient": "Ancient",
    "de_anubis": "Anubis",
    "de_cache": "Cache",
    "de_dust2": "Dust2",
    "de_inferno": "Inferno",
    "de_mirage": "Mirage",
    "de_nuke": "Nuke",
    "de_overpass": "Overpass",
    "de_train": "Train",
    "de_vertigo": "Vertigo",
}

TYPE_NAMES = {43: "Flash", 44: "HE", 45: "Smoke", 46: "Molotov"}
MAX_PER_MAP = 60
MAX_PER_TYPE = 18


def fetch_json(url: str) -> dict:
    request = urllib.request.Request(url, headers={"User-Agent": "cs2-companion-build"})
    with urllib.request.urlopen(request, timeout=60) as response:
        return json.loads(response.read().decode("utf-8"))


def clean_text(value: object) -> str:
    text = str(value or "")
    text = text.replace("\\n", " ").replace("\n", " ").replace("\r", " ")
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def search_url(map_name: str, name: str, lineup_type: str) -> str:
    query = f"CS2 {map_name} {name} {lineup_type} lineup"
    return f"https://www.youtube.com/results?search_query={quote_plus(query)}"


def unique_name(name: str, lineup_type: str, seen: Counter) -> str:
    base = clean_text(name) or f"{lineup_type} lineup"
    key = base.lower()
    seen[key] += 1
    if seen[key] == 1:
        return base
    return f"{base} #{seen[key]}"


def convert(map_key: str, entries: list[dict]) -> list[dict]:
    map_name = MAPS[map_key]
    seen_names: Counter = Counter()
    seen_signatures: set[tuple] = set()
    by_type: dict[str, list[dict]] = defaultdict(list)

    for entry in entries:
        lineup_type = TYPE_NAMES.get(entry.get("type"))
        if not lineup_type:
            continue
        pos = entry.get("pos") or []
        ang = entry.get("ang") or []
        if len(pos) != 3 or len(ang) < 2:
            continue
        try:
            signature = (
                lineup_type,
                round(float(pos[0]), 2),
                round(float(pos[1]), 2),
                round(float(pos[2]), 2),
                round(float(ang[0]), 2),
                round(float(ang[1]), 2),
            )
        except (TypeError, ValueError):
            continue
        if signature in seen_signatures:
            continue
        seen_signatures.add(signature)

        raw_name = clean_text(entry.get("name"))
        desc = clean_text(entry.get("desc")) or "Match the view angle and throw."
        by_type[lineup_type].append(
            {
                "name": unique_name(raw_name, lineup_type, seen_names),
                "side": "Any",
                "type": lineup_type,
                "setpos": f"setpos {float(pos[0]):.3f} {float(pos[1]):.3f} {float(pos[2]):.3f}",
                "setang": f"setang {float(ang[0]):.3f} {float(ang[1]):.3f} 0.000",
                "aim": desc,
                "youtube": search_url(map_name, raw_name or lineup_type, lineup_type),
            }
        )

    # Keep a balanced, useful subset instead of dumping the whole annotation file.
    selected: list[dict] = []
    for lineup_type in ("Smoke", "Flash", "Molotov", "HE"):
        selected.extend(by_type.get(lineup_type, [])[:MAX_PER_TYPE])
    return selected[:MAX_PER_MAP]


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    out_dir = root / "data" / "lineups"
    out_dir.mkdir(parents=True, exist_ok=True)

    data = fetch_json(SOURCE_URL)
    maps = data.get("maps", {})
    total = 0
    for map_key, map_name in MAPS.items():
        lineups = convert(map_key, maps.get(map_key, []))
        if not lineups:
            print(f"skip {map_name}: no lineups found")
            continue
        payload = {
            "map": map_name,
            "source": "Valve grenade annotations (CSAFAP export)",
            "lineups": lineups,
        }
        path = out_dir / f"{map_name.lower()}.json"
        path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
        counts = Counter(item["type"] for item in lineups)
        total += len(lineups)
        print(f"{map_name}: {len(lineups)} lineups {dict(counts)} -> {path.name}")

    print(f"Imported {total} lineups across {len(MAPS)} maps.")


if __name__ == "__main__":
    main()
