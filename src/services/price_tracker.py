# services/price_tracker.py
from services.product_parser import fetch_page_html, extract_text_snippet
from services.llm_utils import call_gemini
import json

def get_price_from_page(url: str) -> float | None:
    html = fetch_page_html(url)
    snippet = extract_text_snippet(html, max_chars=6000)
    prompt = f"""
Extract the current price (numeric) and currency from this snippet. Return ONLY JSON:
{{ "currency": "<currency or null>", "amount": <number or null> }}

Snippet:
{snippet}
"""
    resp = call_gemini(prompt, max_output_tokens=200)
    try:
        j = json.loads(resp)
        return j.get("amount")
    except Exception:
        return None
