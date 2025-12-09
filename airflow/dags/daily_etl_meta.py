from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime, timedelta
from app.etl.meta_ads import MetaAdsFetcher

default_args = {
    'owner': 'airflow',
    'depends_on_past': False,
    'start_date': datetime(2024, 1, 1),
    'email_on_failure': False,
    'email_on_retry': False,
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
}

def run_meta_etl(**context):
    execution_date = context['ds']
    fetcher = MetaAdsFetcher()
    print(f"Running Meta Ads ETL for {execution_date}")

with DAG(
    'daily_etl_meta',
    default_args=default_args,
    description='Daily ETL for Meta Ads',
    schedule_interval=timedelta(days=1),
) as dag:

    t1 = PythonOperator(
        task_id='fetch_meta_ads',
        python_callable=run_meta_etl,
    )
