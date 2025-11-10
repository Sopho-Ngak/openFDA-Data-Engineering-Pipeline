# scripts/orchestrate.py
import logging
from ingest import ingest
from transform import transform
from model import model

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")


def run():
    logging.info("Pipeline starting: ingest -> transform -> model")
    ingest()
    transform()
    model()
    logging.info("Pipeline completed successfully.")


if __name__ == "__main__":
    run()
