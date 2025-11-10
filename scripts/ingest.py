# scripts/ingest.py
import logging
import os
from pathlib import Path
import requests
from dotenv import load_dotenv

load_dotenv()

API_URL = os.getenv("OPENFDA_ENDPOINT")
RAW_PATH = Path("data/raw/openfda_raw.json")

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")


def ingest():
    logging.info("Starting ingestion from openFDA API: %s", API_URL)
    if API_URL is None:
        logging.error("OPENFDA_ENDPOINT not set in environment.")
        raise RuntimeError("OPENFDA_ENDPOINT not set")

    resp = requests.get(API_URL, timeout=30)
    resp.raise_for_status()

    RAW_PATH.parent.mkdir(parents=True, exist_ok=True)
    RAW_PATH.write_text(resp.text, encoding="utf-8")

    logging.info("Saved raw openFDA response to %s", RAW_PATH)


if __name__ == "__main__":
    ingest()
