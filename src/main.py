import os
import threading
import time
from dotenv import load_dotenv
from agents.graph import run_track_flow
from agents import tools

load_dotenv()

CHECK_INTERVAL = int(os.getenv("CHECK_INTERVAL_SECONDS", "60"))

def auto_check_loop(interval_sec=60):
    while True:
        all_tracked = tools.list_tracked()
        for entry in all_tracked:
            url = entry["url"]
            prefs = entry.get("preferences", {})
            target = prefs.get("desired_max_price")
            current, to_order = tools.check_price_and_decide(url, target)
            if current is None:
                continue
            if to_order and not entry.get("ordered", False):
                print(f"[AutoCheck] Condition met — placing order for {url}")
                tools.mark_ordered(url)
        time.sleep(interval_sec)

def start_auto_check(interval_sec=60):
    t = threading.Thread(target=auto_check_loop, args=(interval_sec,), daemon=True)
    t.start()

def print_help():
    print("""
Commands:
  track <url>         - Parse page (via Gemini), ask preferences, and add to tracked list
  prefs <url> <json>  - Update preferences for tracked url (JSON string)
  list                - List tracked products
  check <url>         - Check price & show tracked entry
  order <url>         - Simulate placing an order now
  exit
""")

if __name__ == "__main__":
    start_auto_check(CHECK_INTERVAL)
    print("SnapToKart LangGraph Agent (Gemini via Vertex AI API)")
    print_help()

    while True:
        cmd = input("> ").strip()
        if cmd in ("exit", "quit"):
            break
        if cmd.startswith("track "):
            url = cmd[len("track "):].strip()
            out = run_track_flow(url)
            print("Added:", out["entry"]["url"])
        elif cmd == "list":
            for e in tools.list_tracked():
                print("-", e["url"], "ordered:", e.get("ordered", False))
        elif cmd.startswith("check "):
            url = cmd[len("check "):].strip()
            prefs = next((t.get("preferences", {}) for t in tools.list_tracked() if t["url"] == url), {})
            current, decision = tools.check_price_and_decide(url, prefs.get("desired_max_price") if prefs else None)
            print("Current price:", current, "should_order:", decision)
        elif cmd.startswith("order "):
            url = cmd[len("order "):].strip()
            tools.mark_ordered(url)
            print("Order simulated for", url)
        elif cmd.startswith("prefs "):
            parts = cmd.split(" ", 2)
            if len(parts) < 3:
                print("Usage: prefs <url> <json>")
            else:
                import json
                url = parts[1]
                prefs = json.loads(parts[2])
                tools.update_preferences(url, prefs)
                print("Updated prefs for", url)
        else:
            print_help()
