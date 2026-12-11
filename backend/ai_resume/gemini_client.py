
import os
import time

from dotenv import load_dotenv
from google import genai
from google.genai import errors

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("Gemini API key not found!")

client = genai.Client(api_key=api_key)


def ask_gemini(prompt: str) -> str:

    for attempt in range(2):

        try:
            response = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=prompt
            )

            if not response.text:
                raise ValueError("Gemini returned an empty response.")

            return response.text

        except errors.ServerError:
            if attempt == 0:
                time.sleep(2)
            else:
                return (
                    "Gemini is temporarily unavailable. "
                    "Please try again later."
                )
