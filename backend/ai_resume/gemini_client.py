"""Optional Gemini API client. The app remains usable without an API key."""
import os
import time
from dotenv import load_dotenv

load_dotenv()

def ask_gemini(prompt: str) -> str:
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        return "Gemini is not configured. Set GEMINI_API_KEY to enable AI generation."
    try:
        from google import genai
        from google.genai import errors
    except ImportError:
        return "Gemini is unavailable because google-genai is not installed."

    client = genai.Client(api_key=api_key)
    for attempt in range(2):
        try:
            response = client.models.generate_content(
                model=os.getenv("GEMINI_MODEL", "gemini-2.5-flash"),
                contents=prompt,
            )
            if not response.text:
                raise ValueError("Gemini returned an empty response.")
            return response.text
        except errors.ServerError:
            if attempt == 0:
                time.sleep(2)
            else:
                return "Gemini is temporarily unavailable. Please try again later."
        except Exception as exc:
            return f"Gemini request failed: {exc}"
    return "Gemini is temporarily unavailable. Please try again later."
