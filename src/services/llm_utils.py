# services/llm_utils.py
import os
import requests

# Load API key from environment
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
if not GOOGLE_API_KEY:
    raise RuntimeError("GOOGLE_API_KEY not set. Add it to Codespaces secrets or export in your shell.")

# Use a valid GA model
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "text-bison-001")
GEMINI_URL = f"https://generativelanguage.googleapis.com/v1beta2/models/{GEMINI_MODEL}:generateContent?key={GOOGLE_API_KEY}"

def call_gemini(prompt: str, max_output_tokens: int = 512) -> str:
    """
    Call Vertex AI Generative Language API to get text completion.
    Returns the generated text as a string.
    """
    payload = {
        "temperature": 0.2,
        "maxOutputTokens": max_output_tokens,
        "candidateCount": 1,
        "topP": 0.95,
        "content": [{"type": "text", "text": prompt}],
    }

    try:
        response = requests.post(GEMINI_URL, json=payload, timeout=30)
        response.raise_for_status()
        data = response.json()
        # Extract the generated text
        return data["candidates"][0]["content"][0]["text"]
    except KeyError:
        # Return raw JSON if parsing fails
        return str(data)
    except requests.HTTPError as e:
        print(f"[Gemini API Error] {e} - {e.response.text}")
        return ""
    except Exception as e:
        print(f"[Gemini Unexpected Error] {e}")
        return ""
