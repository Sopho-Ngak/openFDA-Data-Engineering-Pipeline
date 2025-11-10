import sys
import os


# For local imports from scripts/
sys.path.append(os.path.join(os.path.dirname(__file__), "../scripts"))


from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime


from ingest import ingest
from transform import transform
from model import model

default_args = {
    "owner": "airflow",
    "start_date": datetime(2025, 11, 7),
}

with DAG(
    "openfda_pipeline",
    default_args=default_args,
    schedule_interval="*/5 * * * *",  # every 5 minutes
    catchup=False,
    description="Pipeline for ingesting and modeling openFDA health data"
):

    ingest_task = PythonOperator(
        task_id="ingest_openfda",
        python_callable=ingest,
    )

    transform_task = PythonOperator(
        task_id="transform_openfda",
        python_callable=transform,
    )

    model_task = PythonOperator(
        task_id="load_and_model_openfda",
        python_callable=model,
    )

    ingest_task >> transform_task >> model_task
