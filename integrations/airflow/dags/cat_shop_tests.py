"""Runs the shop tests with CAT CLI: the smoke tests first, the rest only when they passed.

catcli run exits with code 10 unless every selected test passed, and a BashOperator task
fails on a non-zero exit code, so a failed test is a failed task. -i runs only the tests
with the tag, -e all the others.

CAT_LICENSE_KEY has to be in the environment of the Airflow worker; the task passes the
environment on to catcli, which reads the key from it itself.
"""
import os
from datetime import datetime
from pathlib import Path

from airflow.providers.standard.operators.bash import BashOperator
from airflow.sdk import DAG

# The folder of this repository; set CAT_EXAMPLES when the DAG file is copied elsewhere.
REPO = os.environ.get("CAT_EXAMPLES", str(Path(__file__).resolve().parents[3]))
PROJECT = f"{REPO}/integrations/airflow/pipeline-tests.cat.yaml"
CATCLI = os.environ.get("CATCLI", "catcli")

with DAG(
    dag_id="cat_shop_tests",
    schedule="0 2 * * *",   # every night at 2:00; None to run it only when triggered
    start_date=datetime(2026, 12, 1),
    catchup=False,
    tags=["cat"],
) as dag:
    smoke = BashOperator(
        task_id="smoke_tests",
        bash_command=f'"{CATCLI}" run -p "{PROJECT}" -i smoke -l Error',
    )
    rest = BashOperator(
        task_id="the_rest_of_the_tests",
        bash_command=f'"{CATCLI}" run -p "{PROJECT}" -e smoke -l Error',
    )
    smoke >> rest
