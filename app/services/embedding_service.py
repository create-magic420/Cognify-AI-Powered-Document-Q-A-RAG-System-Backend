
import os
import requests

from dotenv import load_dotenv

load_dotenv()

ACCOUNT_ID = os.getenv("CLOUDFLARE_ACCOUNT_ID")
API_TOKEN = os.getenv("CLOUDFLARE_API_TOKEN")

MODEL_NAME = "@cf/baai/bge-small-en-v1.5"

API_URL = (
    f"https://api.cloudflare.com/client/v4/accounts/"
    f"{ACCOUNT_ID}/ai/run/{MODEL_NAME}"
)


def generate_embedding(text: str) -> list[float]:

    if not ACCOUNT_ID or not API_TOKEN:
        raise ValueError("Cloudflare credentials are missing")

    if not text or not text.strip():
        raise ValueError("Text cannot be empty")

    headers = {
        "Authorization": f"Bearer {API_TOKEN}",
        "Content-Type": "application/json",
    }

    payload = {
        "text": [text]
    }

    try:
        response = requests.post(
            API_URL,
            headers=headers,
            json=payload,
            timeout=60
        )

        response.raise_for_status()

        result = response.json()

        if not result.get("success"):
            raise RuntimeError(
                f"Cloudflare API error: {result.get('errors')}"
            )

        embedding = result["result"]["data"][0]

        if len(embedding) != 384:
            raise ValueError(
                f"Expected 384 dimensions, received {len(embedding)}"
            )

        return embedding

    except requests.RequestException as error:
        raise RuntimeError(
            f"Cloudflare embedding request failed: {error}"
        ) from error
