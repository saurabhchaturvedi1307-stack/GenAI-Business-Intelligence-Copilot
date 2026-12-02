
import os
import time
from dotenv import load_dotenv
from google import genai
from google.genai import errors

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("API key missing. Check your .env file.")

client = genai.Client(api_key=api_key)

models = [
    "gemini-3.8-flash",
    "gemini-3.5-flash-lite"
]

for model in models:
    print(f"\nTrying model: {model}")

    for attempt in range(3):
        try:
            response = client.models.generate_content(
                model=model,
                contents="Say hello to my Business Intelligence Copilot project."
            )

            print("\nSUCCESS! Gemini is connected.")
            print(response.text)
            raise SystemExit

        except errors.ServerError as e:
            print(f"Server busy. Attempt {attempt + 1}/3")
            if attempt < 2:
                time.sleep(10)

        except Exception as e:
            print(f"Error: {e}")
            break

print("\nAll attempts failed. Google API service may be temporarily unavailable.")
