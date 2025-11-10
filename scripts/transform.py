# scripts/transform.py
import logging
from pathlib import Path
import json
from dotenv import load_dotenv
import os
import polars as pl
from datetime import datetime

load_dotenv()

RAW_PATH = Path("data/raw/openfda_raw.json")
PROCESSED_PATH = Path("data/processed/openfda_events.parquet")

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")


def _safe_get(dct, *keys, default=None):
    """Nested safe get for dicts."""
    cur = dct
    for k in keys:
        if not isinstance(cur, dict):
            return default
        cur = cur.get(k)
        if cur is None:
            return default
    return cur


def _extract_flat(record: dict):
    """
    Given one 'results' record from openFDA drug/event endpoint,
    return a flattened dict with the fields we care about.
    """
    # Many fields live under nested structures
    # doc-level id if present
    safety_id = record.get("safetyreportid") or record.get("safety_report_id") or record.get("safetyreportid", None) or record.get("primaryid", None)
    # event-level fields
    serious = record.get("serious") or record.get("seriousness", None) or None
    receivedate = record.get("receivedate")  # often YYYYMMDD or similar

    # patient/drug: take first drug if present
    patient: dict = record.get("patient", {})
    drugs = patient.get("drug") or []
    drug0 = drugs[0] if isinstance(drugs, list) and drugs else {}
    medicinalproduct = drug0.get("medicinalproduct") or drug0.get("drugname") or None
    drugindication = drug0.get("drugindication") or None

    # patient/reactions: list of reactionmeddrapt
    reactions = patient.get("reaction") or []
    reaction_list = []
    if isinstance(reactions, list):
        for r in reactions:
            if isinstance(r, dict):
                reaction_list.append(r.get("reactionmeddrapt") or r.get("reaction", None))
    reactions_joined = ", ".join([r for r in reaction_list if r])

    # event outcomes or seriousness if present
    outcome = patient.get("patientonsetageunit", None)  # optional example; leave flexible

    return {
        "safety_id": safety_id,
        "serious": serious,
        "receivedate": receivedate,
        "drug_name": medicinalproduct,
        "drug_indication": drugindication,
        "reactions": reactions_joined
    }


def transform():
    logging.info("Starting transform step...")

    if not RAW_PATH.exists():
        logging.error("Raw file not found: %s", RAW_PATH)
        raise FileNotFoundError(RAW_PATH)

    raw_text = RAW_PATH.read_text(encoding="utf-8")
    payload: dict = json.loads(raw_text)

    results = payload.get("results") or []
    logging.info("Found %d results in raw payload", len(results))

    flat_records = []
    for rec in results:
        flat = _extract_flat(rec)
        # Normalize basic fields
        # ensure strings and basic cleaning
        flat["drug_name"] = flat["drug_name"].upper() if flat.get("drug_name") else None
        flat["drug_indication"] = flat["drug_indication"].title() if flat.get("drug_indication") else None
        flat["reactions"] = flat["reactions"].title() if flat.get("reactions") else None

        # parse receivedate to ISO date if it's in YYYYMMDD
        rd = flat.get("receivedate")
        parsed_date = None
        if rd:
            try:
                parsed_date = datetime.strptime(rd, "%Y%m%d").date()
            except Exception:
                parsed_date = None
        flat["received_date"] = parsed_date.isoformat() if parsed_date else None

        flat_records.append(flat)

    if not flat_records:
        logging.warning("No flat records extracted.")
    else:
        logging.info("Writing %d processed records to parquet", len(flat_records))
        df = pl.from_records(flat_records)
        PROCESSED_PATH.parent.mkdir(parents=True, exist_ok=True)
        df.write_parquet(PROCESSED_PATH)
        logging.info("Processed data saved to %s", PROCESSED_PATH)


if __name__ == "__main__":
    transform()
