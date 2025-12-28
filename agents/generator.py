import os
import requests
from dotenv import load_dotenv

# Load environment variables from .env
load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

BASE_URL = "https://generativelanguage.googleapis.com/v1beta"


def _get_supported_text_model():
    """
    Detects which text generation model is actually enabled
    for the given Gemini API key.
    This avoids hardcoding model names.
    """

    response = requests.get(
        f"{BASE_URL}/models?key={API_KEY}",
        timeout=30
    )
    response.raise_for_status()

    models = response.json().get("models", [])

    # Prefer Gemini text models if available
    for model in models:
        methods = model.get("supportedGenerationMethods", [])
        name = model.get("name", "").lower()

        if (
            ("generatecontent" in [m.lower() for m in methods] or
             "generatetext" in [m.lower() for m in methods])
            and ("gemini" in name or "text" in name)
        ):
            return model["name"]

    # Absolute fallback: any model that supports text generation
    for model in models:
        if "generateText" in model.get("supportedGenerationMethods", []):
            return model["name"]

    raise RuntimeError("No text generation model available for this API key")


def generate_headline(winning_headline: str) -> str:
    """
    Generates ONE clean hiring headline.
    No explanations, no markdown, no extra lines.
    """

    model_name = _get_supported_text_model()

    prompt = f"""
You are generating a hiring headline.

RULES:
- Output ONLY ONE headline
- No explanations
- No bullet points
- No markdown
- No quotes
- One single line only

Current headline:
{winning_headline}

Improved headline:
"""

    # Decide API method based on model capability
    if "generateText" in model_name:
        url = f"{BASE_URL}/{model_name}:generateText"
        payload = {
            "prompt": {
                "text": prompt
            }
        }
    else:
        url = f"{BASE_URL}/{model_name}:generateContent"
        payload = {
            "contents": [
                {
                    "parts": [
                        {"text": prompt}
                    ]
                }
            ]
        }

    response = requests.post(
        f"{url}?key={API_KEY}",
        json=payload,
        timeout=30
    )

    if response.status_code != 200:
        raise Exception(
            f"Gemini API error {response.status_code}: {response.text}"
        )

    data = response.json()

    # Extract text safely for both response formats
    if "candidates" in data and "content" in data["candidates"][0]:
        raw_text = data["candidates"][0]["content"]["parts"][0]["text"]
    elif "candidates" in data and "output" in data["candidates"][0]:
        raw_text = data["candidates"][0]["output"]
    else:
        raise RuntimeError("Unexpected Gemini response format")

    # ---------------- CLEANUP LOGIC ----------------
    # Take first non empty line only
    headline = raw_text.strip().split("\n")[0]

    # Remove stray formatting characters
    headline = headline.strip(" *\"'")

    return headline
