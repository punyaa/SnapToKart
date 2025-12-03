import requests
from bs4 import BeautifulSoup
from services.llm_utils import call_gemini
import json

def fetch_page_html(url: str, timeout: int = 8) -> str:
    try:
        r = requests.get(url, timeout=timeout, headers={"User-Agent": "snaptokart-agent/1.0"})
        return r.text
    except Exception:
        return ""

def extract_text_snippet(html: str, max_chars: int = 12000) -> str:
    soup = BeautifulSoup(html, "lxml")
    for s in soup(["script", "style", "noscript", "svg"]):
        s.decompose()
    text = soup.get_text(separator="\n")
    text = "\n".join(line.strip() for line in text.splitlines() if line.strip())
    return text[:max_chars]

def parse_product_via_llm(url: str) -> dict:
    html = fetch_page_html(url)
    snippet = extract_text_snippet(html)
    prompt = f"""
You are a helpful assistant that extracts structured product information from a product page.
Return **ONLY** valid JSON with the following schema:

{{
  "url": "<page url>",
  "name": "<product name or title>",
  "category": "<electronics|clothing|household|accessory|general>",
  "price": {{ "currency": "<INR|USD|...|null>", "amount": <number|null> }},
  "attributes": {{ "<key>": "<value>", ... }}
}}

Page URL: {url}
Page text:
{snippet}
"""
    resp = call_gemini(prompt)
    try:
        parsed = json.loads(resp)
    except Exception:
        parsed = {
            "url": url,
            "name": snippet.split("\n")[0][:120] if snippet else "Unknown product",
            "category": "general",
            "price": {"currency": None, "amount": None},
            "attributes": {}
        }
    return parsed
