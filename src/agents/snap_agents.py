import time
import threading
from llm_utils import call_gemini

tracked_products = {}  # url → product metadata


def extract_product_info(url: str) -> dict:
    """Uses Gemini to extract product info from the URL."""
    prompt = f"""
Analyze the product page link below.
Extract the following fields:
- product_name
- category (electronics, clothing, accessories, household, etc.)
- key_specs (memory/size/color/variant info if any)
- listed_price (currency + number)
Return ONLY valid JSON.

URL: {url}
"""
    try:
        response = call_gemini(prompt)
        import json
        return json.loads(response)
    except Exception:
        return {"error": "Could not parse product details", "raw": response}


def ask_user_preferences(product: dict) -> dict:
    """Asks Gemini what clarifications we should request from user."""
    prompt = f"""
Given this extracted product info:

{product}

Tell me what user preferences I should ask for.
Rules:
- If category is CLOTHING → ask for size, color
- If category is ELECTRONICS → ask for memory/storage preference
- Always ask for 'desired_max_price'
Return ONLY a JSON list of questions.
"""

    response = call_gemini(prompt)

    try:
        import json
        return json.loads(response)
    except:
        return ["What is your preferred variant?", "What is your desired max price?"]


def track_product(url: str):
    """Adds a product to tracking."""
    info = extract_product_info(url)
    tracked_products[url] = {
        "info": info,
        "user_preferences": {},
        "target_price": None
    }

    preference_questions = ask_user_preferences(info)

    return {
        "message": "Product added for tracking",
        "product_info": info,
        "questions_to_ask_user": preference_questions
    }


def update_user_preferences(url: str, preferences: dict):
    """Stores user answers (size, storage, max price)."""
    if url not in tracked_products:
        return "Product not found."

    tracked_products[url]["user_preferences"] = preferences
    if "desired_max_price" in preferences:
        tracked_products[url]["target_price"] = float(preferences["desired_max_price"])

    return "Preferences updated."


def check_tracking(url: str):
    """Returns all details about a tracked product."""
    return tracked_products.get(url, "Not being tracked.")


def simulate_price_check(url: str) -> float:
    """This simulates checking current price (replace later with scraper)."""
    import random
    return round(random.uniform(10, 200), 2)


def place_order(url: str):
    """Simulated order API."""
    return f"Order placed successfully for {url}! 🎉"


def auto_check():
    """Periodically checks prices and places order automatically."""
    while True:
        for url, data in tracked_products.items():
            if not data.get("target_price"):
                continue

            current_price = simulate_price_check(url)

            if current_price <= data["target_price"]:
                print(f"\n🔥 Price dropped! {current_price} <= {data['target_price']}")
                print(place_order(url))

        time.sleep(60)  # check every 60 seconds


def start_auto_order(interval_sec=60):
    """Starts a background price-check thread."""
    thread = threading.Thread(target=auto_check, daemon=True)
    thread.start()
    print("Auto-order thread started.")
