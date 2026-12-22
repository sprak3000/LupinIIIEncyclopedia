#!/usr/bin/env python3
"""Fetch Anime News Network cast & staff XML data and save as Hugo data/ann/<id>.json.

Usage:
  python3 scripts/fetch-ann.py                 # Refresh all ann_id values found in content/ or data/ann/
  python3 scripts/fetch-ann.py 127 1039 2098   # Fetch specific ANN anime IDs
"""

import json
import os
import re
import sys
import time
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = REPO_ROOT / "data" / "ann"
CONTENT_DIR = REPO_ROOT / "content"
ANN_API_URL = "https://cdn.animenewsnetwork.com/encyclopedia/api.xml?anime="
BATCH_SIZE = 45


def discover_ids() -> list[int]:
    ids: set[int] = set()
    if CONTENT_DIR.exists():
        for md in CONTENT_DIR.rglob("*.md"):
            text = md.read_text(encoding="utf-8", errors="ignore")
            for m in re.finditer(r"^\s*ann_id:\s*(\d+)", text, re.MULTILINE):
                ids.add(int(m.group(1)))
    if DATA_DIR.exists():
        for jf in DATA_DIR.glob("*.json"):
            if jf.stem.isdigit():
                ids.add(int(jf.stem))
    route_anime = REPO_ROOT / "route" / "anime.php"
    if route_anime.exists():
        text = route_anime.read_text(encoding="utf-8", errors="ignore")
        for m in re.finditer(r"withAnimeNewsNetworkData\((\d+)\)", text):
            ids.add(int(m.group(1)))
    return sorted(ids)


def fetch_batch(batch: list[int]) -> ET.Element:
    url = ANN_API_URL + "/".join(str(i) for i in batch)
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "LupinIIIEncyclopedia-HugoMigration/1.0"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        xml_bytes = resp.read()
    return ET.fromstring(xml_bytes)


def parse_anime(anime_el: ET.Element) -> dict:
    ann_id = int(anime_el.attrib.get("id", "0"))
    name = anime_el.attrib.get("name", "")

    cast_ja: list[dict] = []
    for cast_el in anime_el.findall("cast"):
        if cast_el.attrib.get("lang") != "JA":
            continue
        role_el = cast_el.find("role")
        person_el = cast_el.find("person")
        if role_el is None or person_el is None:
            continue
        role = (role_el.text or "").strip()
        person = (person_el.text or "").strip()
        person_id = person_el.attrib.get("id", "").strip()
        if role and person:
            cast_ja.append({"role": role, "person": person, "person_id": person_id})

    staff_groups: list[dict] = []
    staff_map: dict[str, list[dict]] = {}
    for staff_el in anime_el.findall("staff"):
        task_el = staff_el.find("task")
        person_el = staff_el.find("person")
        if task_el is None or person_el is None:
            continue
        task = (task_el.text or "").strip()
        person = (person_el.text or "").strip()
        person_id = person_el.attrib.get("id", "").strip()
        if not task or not person:
            continue
        if task not in staff_map:
            staff_map[task] = []
            staff_groups.append({"task": task, "people": staff_map[task]})
        entry = {"person": person, "person_id": person_id}
        if entry not in staff_map[task]:
            staff_map[task].append(entry)

    return {
        "id": ann_id,
        "name": name,
        "cast": cast_ja,
        "staff": staff_groups,
    }


def main() -> int:
    if len(sys.argv) > 1:
        ids = sorted({int(a) for a in sys.argv[1:]})
    else:
        ids = discover_ids()

    if not ids:
        print("No ANN IDs found.", file=sys.stderr)
        return 1

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    fetched = 0
    for idx in range(0, len(ids), BATCH_SIZE):
        batch = ids[idx : idx + BATCH_SIZE]
        if idx > 0:
            time.sleep(1.5)
        print(f"Fetching batch of {len(batch)} ANN IDs ({batch[0]}..{batch[-1]})...")
        root = fetch_batch(batch)
        for anime_el in root.findall("anime"):
            data = parse_anime(anime_el)
            out_path = DATA_DIR / f"{data['id']}.json"
            out_path.write_text(
                json.dumps(data, ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
            )
            fetched += 1

    missing = [i for i in ids if not (DATA_DIR / f"{i}.json").exists()]
    print(f"Saved {fetched}/{len(ids)} ANN JSON files to {DATA_DIR}")
    if missing:
        print(f"Warning: missing IDs: {missing}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
