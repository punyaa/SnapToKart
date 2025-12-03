import json
import os
from services.product_parser import parse_product_via_llm

TRACK_FILE = "tracked_products.json"

def load_json_file(file_path):
    if os.path.exists(file_path):
        with open(file_path, "r", encoding="utf-8") as f:
            return json.load(f)
    return []

def save_json_file(data, file_path):
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

def list_tracked():
    return load_json_file(TRACK_FILE)

def save_tracked(entry):
    tracked = list_tracked()
    if not any(e["url"] == entry["url"] for e in tracked):
        tracked.append(entry)
    save_json_file(tracked, TRACK_FILE)

def update_preferences(url, prefs):
    tracked = list_tracked()
    for e in tracked:
        if e["url"] == url:
            e["preferences"] = prefs
    save_json_file(tracked, TRACK_FILE)

def mark_ordered(url):
    tracked = list_tracked()
    for e in tracked:
        if e["url"] == url:
            e["ordered"] = True
    save_json_file(tracked, TRACK_FILE)

def check_price_and_decide(url, target_price=None):
    entry = next((e for e in list_tracked() if e["url"] == url), None)
    if not entry:
        return None, False
    current_price = entry.get("price", {}).get("amount")
    to_order = False
    if current_price is not None and target_price is not None:
        to_order = current_price <= target_price
    return current_price, to_order
