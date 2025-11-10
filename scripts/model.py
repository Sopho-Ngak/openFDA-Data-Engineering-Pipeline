# scripts/model.py
import logging
import os
from dotenv import load_dotenv, find_dotenv
import polars as pl
from pathlib import Path
import psycopg2
from psycopg2.extras import execute_values

load_dotenv(find_dotenv())

DB_NAME = os.getenv("POSTGRES_DB")
DB_USER = os.getenv("POSTGRES_USER")
DB_PASS = os.getenv("POSTGRES_PASSWORD")
DB_HOST = os.getenv("POSTGRES_HOST")
DB_PORT = int(os.getenv("POSTGRES_PORT", 5432))

PROCESSED_PATH = Path("data/processed/openfda_events.parquet")

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")


# log credentials for debugging (remove in production)
logging.info("Postgres connection details: DB_NAME=%s, DB_USER=%s, DB_HOST=%s, DB_PORT=%s",
             DB_NAME, DB_USER, DB_HOST, DB_PORT)

def _connect(dbtname=DB_NAME):
    conn = psycopg2.connect(
        dbname=dbtname,
        user=DB_USER,
        password=DB_PASS,
        host=DB_HOST,
        port=DB_PORT
    )
    return conn

def _connect_db_assigment():
    conn = _connect()
    conn.autocommit = True
    cur = conn.cursor()
    try:
        cur.execute(f"CREATE DATABASE assignment_db;")
        conn.commit()
        cur.close()
        conn.close()
    except psycopg2.errors.DuplicateDatabase:
        logging.info("Database assignment_db already exists, skipping creation.")

    # reconnect to the specific database
    conn = _connect(dbtname='assignment_db')
    return conn


def model():
    logging.info("Starting model step, connecting to Postgres at %s:%s", DB_HOST, DB_PORT)
    conn = _connect_db_assigment()
    cur = conn.cursor()

    logging.info("Creating staging table stg_openfda_events if not exists.")
    cur.execute("""
    CREATE TABLE IF NOT EXISTS stg_openfda_events (
        safety_id TEXT PRIMARY KEY,
        serious TEXT,
        received_date DATE,
        drug_name TEXT,
        drug_indication TEXT,
        reactions TEXT
    );
    """)

    if not PROCESSED_PATH.exists():
        logging.error("Processed parquet not found at %s", PROCESSED_PATH)
        raise FileNotFoundError(PROCESSED_PATH)

    df = pl.read_parquet(PROCESSED_PATH)
    logging.info("Loaded processed parquet into polars DataFrame with %d rows", df.height)

    # convert nulls to None and prepare list of tuples

    rows = []
    for r in df.to_dicts():
        rows.append((
            r.get("safety_id"),
            r.get("serious"),
            r.get("received_date"),
            r.get("drug_name"),
            r.get("drug_indication"),
            r.get("reactions"),
        ))

    logging.info("Inserting %d rows into stg_openfda_events (upsert)", len(rows))
    execute_values(
        cur,
        """
        INSERT INTO stg_openfda_events (
            safety_id, serious, received_date, drug_name, drug_indication, reactions
        ) VALUES %s
        ON CONFLICT (safety_id) DO UPDATE SET
            serious = EXCLUDED.serious,
            received_date = EXCLUDED.received_date,
            drug_name = EXCLUDED.drug_name,
            drug_indication = EXCLUDED.drug_indication,
            reactions = EXCLUDED.reactions;
        """,
        rows,
        page_size=100
    )

    # Build analytics mart 1: aggregated counts per drug
    logging.info("Creating mart: mart_drug_summary (aggregations per drug_name)")
    cur.execute("DROP TABLE IF EXISTS mart_drug_summary;")
    cur.execute("""
        CREATE TABLE mart_drug_summary AS
        SELECT
            COALESCE(drug_name, 'UNKNOWN') AS drug_name,
            COUNT(*) AS total_reports,
            SUM(CASE WHEN serious = '1' THEN 1 ELSE 0 END) AS serious_reports,
            MAX(received_date) AS last_report_date
        FROM stg_openfda_events
        GROUP BY drug_name;
    """)

    # Marty 2: top reactions per drug (materialized as a table of drug -> reaction -> count)
    logging.info("Creating mart: mart_drug_reactions")
    cur.execute("DROP TABLE IF EXISTS mart_drug_reactions;")
    cur.execute("""
        CREATE TABLE mart_drug_reactions AS
        SELECT
            drug_name,
            reactions,
            COUNT(*) AS reaction_count
        FROM stg_openfda_events
        WHERE reactions IS NOT NULL AND reactions <> ''
        GROUP BY drug_name, reactions;
    """)

    # indexes for optimization
    logging.info("Creating indexes for optimization")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_stg_drug ON stg_openfda_events(drug_name);")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_mart_drug ON mart_drug_summary(drug_name);")

    conn.commit()
    cur.close()
    conn.close()
    logging.info("Model step completed successfully.")


if __name__ == "__main__":
    model()
