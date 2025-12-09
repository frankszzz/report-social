from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime, timedelta
import asyncio
from app.etl.google_ads import GoogleAdsFetcher

default_args = {
    'owner': 'airflow',
    'depends_on_past': False,
    'start_date': datetime(2024, 1, 1),
    'email_on_failure': False,
    'email_on_retry': False,
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
}

def run_google_etl(**context):
    execution_date = context['ds']
    fetcher = GoogleAdsFetcher()
    # In a real DAG, we would run the async fetcher here
    # asyncio.run(fetcher.fetch_daily_metrics(execution_date, execution_date))
    print(f"Running Google Ads ETL for {execution_date}")

with DAG(
    'daily_etl_google',
    default_args=default_args,
    description='Daily ETL for Google Ads',
    schedule_interval=timedelta(days=1),
) as dag:

    t1 = PythonOperator(
        task_id='fetch_google_ads',
        python_callable=run_google_etl,
    )
