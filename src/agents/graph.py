from services.product_parser import parse_product_via_llm

def run_track_flow(url: str):
    """
    1. Parse product info via LLM
    2. Ask user for preferences interactively
    3. Save entry
    """
    info = parse_product_via_llm(url)
    print(f"Detected product: {info['name']} ({info['category']})")
    prefs = {}

    if info['category'] == "clothing":
        size = input("Enter preferred size (e.g., S, M, L): ")
        prefs["size"] = size
    elif info['category'] == "electronics":
        mem = input("Enter preferred memory/spec (e.g., 16GB, 256GB): ")
        prefs["memory"] = mem

    price = input(f"Current price detected: {info.get('price', {}).get('amount')} {info.get('price', {}).get('currency')}.\nEnter your desired max price (or leave blank): ")
    if price.strip():
        try:
            prefs["desired_max_price"] = float(price.strip())
        except:
            prefs["desired_max_price"] = None

    entry = {**info, "preferences": prefs, "ordered": False}
    from agents import tools
    tools.save_tracked(entry)
    return {"entry": entry}
