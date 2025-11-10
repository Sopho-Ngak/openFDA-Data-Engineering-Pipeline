# openFDA Healthcare Data Engineering Pipeline

A scalable data engineering pipeline designed to extract, transform, and load (ETL) openFDA healthcare datasets. This project automates data ingestion from FDA public APIs, cleans and normalizes the data, and stores it in a structured data warehouse for analytics and reporting. Built with modern data engineering tools to support reproducibility, performance, and compliance with healthcare data standards.

Key Features:

🔗 Automated data extraction from openFDA APIs

🧹 Data cleaning, validation, and transformation workflows

🗃️ Storage in a cloud-based or local data warehouse

📊 Support for analytics, dashboards, and machine learning pipelines

⚙️ Modular and scalable architecture for easy integration

A fully containerized end-to-end data pipeline built for a healthcare analytics use case using:

* Airflow (for orchestration)

* Python + Polars (for fast data processing)

* PostgreSQL (for staging + analytics marts)

* docker-compose (for reproducible environments)

* openFDA API (public drug adverse event data)

* .env for secure configuration management

This project was built as part of a Data Engineer technical assessment and demonstrates ingestion, transformation, modeling, optimization, and orchestration capabilities.


# 📦 1. Requirements

Make sure you have installed:
* Docker ≥ 20
* docker-compose ≥ v2
* 8GB RAM recommended (Airflow can be memory-hungry)

No other local dependencies are needed — everything runs in containers.

# 🚀 2. Getting Started
The is a makefile to help you get started quickly.
## Step-by-Step Commands to run everything:
1. Start Postgres and Airflow services:
```bash
make postgres
```
2. Initialize Airflow (migrate database and create the admin user)
```bash
make airflow-init
```
3. Start all services (Airflow webserver, scheduler, and Postgres)
```bash
make up
```
4. Access the Airflow web UI at http://localhost:8080 (login with admin / admin)
5. Trigger the `openfda_healthcare_pipeline` DAG manually from the Airflow UI
6. Monitor the DAG run and tasks from the Airflow UI
7. Bring everything down and clean up:
```bash
make down
```



8. Access the Postgres database to run analytics queries:
```bash
make db-shell
```
9. (Optional) To run the pipeline locally without Airflow orchestration:
```bash
make local-run
```
# Addtional commands:
* View Airflow webserver logs:
```bash
make logs-webserver
```
* View Airflow scheduler logs:
```bash
make logs-scheduler
```

# 🧰 3. Project Structure

```bash
openFDA-Data-Engineering-Pipeline/
 ├── airflow/
 │ ├── dags/
 │ │ └── openfda_pipeline_dag.py
 │ ├── logs/
 │ └── plugins/
 │
 ├── scripts/
 │ ├── ingest.py
 │ ├── model.py
 │ ├── orchestrate.py
 │ └── transform.py
 │
 ├── .dockerignore
 ├── .env
 ├── .gitignore
 ├── docker-compose.yml
 ├── Dockerfile
 ├── Makefile
 ├── README.md
 └── requirements.txt
```

# Contributing
Contributions are welcome! Please open issues or pull requests for bug fixes, enhancements, or new features.

