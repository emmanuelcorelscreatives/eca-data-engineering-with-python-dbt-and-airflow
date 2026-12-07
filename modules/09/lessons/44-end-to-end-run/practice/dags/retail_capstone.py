import pendulum
from airflow.sdk import dag, task, get_current_context
from capstone_tasks import prepare, ingest, build, publish

@dag(dag_id='retail_capstone',schedule=None,start_date=pendulum.datetime(2026,1,1,tz='UTC'),catchup=False,max_active_runs=1)
def retail_capstone():
    @task(retries=0)
    def setup(): prepare()
    @task(retries=0)
    def ingest_file(): return ingest('file',get_current_context()['run_id'])
    @task(retries=0)
    def ingest_api(): return ingest('api',get_current_context()['run_id'])
    @task(retries=0)
    def dbt_build(): return build(get_current_context()['run_id'])
    @task(retries=0)
    def publish_reporting(artifact): publish(get_current_context()['run_id'],artifact)
    initial=setup(); file=ingest_file(); api=ingest_api(); initial >> [file,api]
    built=dbt_build(); [file,api] >> built; publish_reporting(built)

capstone_dag=retail_capstone()
