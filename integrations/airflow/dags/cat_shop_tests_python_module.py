"""The same tests through the CAT Python module instead of CAT CLI.

invoke_project returns the summary and raises nothing on a failed test, so the task reads
the summary and fails itself: a failed test is a failed task, as with CAT CLI's exit code.

CAT_LICENSE_KEY has to be in the environment of the Airflow worker. Install the module in
the same Python environment as Airflow: pip install justcatit
"""
import os
from datetime import datetime
from pathlib import Path

from airflow.sdk import DAG, task

# The folder of this repository; set CAT_EXAMPLES when the DAG file is copied elsewhere.
REPO = os.environ.get("CAT_EXAMPLES", str(Path(__file__).resolve().parents[3]))
PROJECT = f"{REPO}/integrations/airflow/pipeline-tests.cat.yaml"


def run_cat(include_tags=None, exclude_tags=None):
    from justcatit import cat   # imported here: the module is only needed by the task

    summary = cat.invoke_project(PROJECT, include_tags=include_tags, exclude_tags=exclude_tags)
    print(f"{summary.PassedCount} of {summary.TotalCount} tests passed")
    if summary.FailedCount > 0 or summary.ErrorCount > 0 or summary.TotalCount == 0:
        raise RuntimeError(f"{summary.FailedCount} tests failed, {summary.ErrorCount} ended with an error")


with DAG(
    dag_id="cat_shop_tests_python_module",
    schedule=None,   # runs when triggered
    start_date=datetime(2026, 12, 1),
    catchup=False,
    tags=["cat"],
) as dag:
    @task
    def smoke_tests():
        run_cat(include_tags="smoke")

    @task
    def the_rest_of_the_tests():
        run_cat(exclude_tags="smoke")

    smoke_tests() >> the_rest_of_the_tests()
