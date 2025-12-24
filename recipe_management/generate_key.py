from uuid import uuid4
from dotenv import load_dotenv, set_key
import os

def generate_and_save_api_key():
    load_dotenv()
    api_key = str(uuid4())
    print(f"Generated API Key: {api_key}")

    env_file = os.path.join(os.path.dirname(__file__), ".env")
    if not os.path.isfile(env_file):
        open(env_file, "w").close()

    existing = os.getenv("API_KEYS", "").strip()
    if existing:
        existing = existing.strip(", ")
        new_keys = f"{existing},{api_key}"
    else:
        new_keys = api_key

    set_key(env_file, "API_KEYS", new_keys)
    print(f"API_KEYS updated: {new_keys}")

if __name__ == "__main__":
    generate_and_save_api_key()

