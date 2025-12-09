from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime, timedelta
import asyncio
from app.etl.store_revenue import StoreRevenueFetcher

default_args = {
    'owner': 'airflow',
    'depends_on_past': False,
    'start_date': datetime(2024, 1, 1),
    'email_on_failure': False,
    'email_on_retry': False,
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
}

def run_store_etl(**context):
    execution_date = context['ds']
    fetcher = StoreRevenueFetcher()
    # In a real DAG, we would run the async fetcher here
    # asyncio.run(fetcher.fetch_daily_metrics(execution_date, execution_date))
    print(f"Running Store Revenue ETL for {execution_date}")

with DAG(
    'daily_etl_store',
    default_args=default_args,
    description='Daily ETL for Store Revenue',
    schedule_interval=timedelta(days=1),
) as dag:

    t1 = PythonOperator(
        task_id='fetch_store_revenue',
        python_callable=run_store_etl,
    )
