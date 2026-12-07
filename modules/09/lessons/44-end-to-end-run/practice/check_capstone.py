"""Exercise one coherent local capstone. Requires a NEW, empty local database."""
import argparse
from contextlib import closing
import hashlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import subprocess
import sys
import threading

ROOT=Path(__file__).resolve().parent


def run(output,dbt):
    import psycopg2
    output=output.resolve(); output.mkdir(parents=True,exist_ok=False)
    # Require explicit lab destination and never inherit another Airflow setup.
    for name in ('PGHOST','PGPORT','PGUSER','PGDATABASE'):
        if not os.environ.get(name): raise ValueError('Set '+name+' to the new local lab database')
    if not (os.environ['PGHOST'].startswith('/') or os.environ['PGHOST'] in ('127.0.0.1','localhost')):
        raise ValueError('Only a local lab PostgreSQL endpoint is accepted')
    with closing(psycopg2.connect('')) as conn,conn.cursor() as cur:
        cur.execute("SELECT count(*) FROM information_schema.tables WHERE table_schema NOT IN ('pg_catalog','information_schema')")
        if cur.fetchone()[0]: raise ValueError('Requires a new empty database; no tables will be cleared automatically')
    raw=(ROOT/'fixtures/api.json').read_bytes()
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path!='/orders': self.send_error(404); return
            self.send_response(200); self.send_header('Content-Type','application/json'); self.send_header('Content-Length',str(len(raw))); self.end_headers(); self.wfile.write(raw)
        def log_message(self,*args): pass
    server=ThreadingHTTPServer(('127.0.0.1',0),Handler); thread=threading.Thread(target=server.serve_forever,daemon=True); thread.start()
    home=output/'airflow-home'
    env={k:v for k,v in os.environ.items() if not k.startswith('AIRFLOW')}
    env.update(AIRFLOW_HOME=str(home),AIRFLOW__CORE__DAGS_FOLDER=str(ROOT/'dags'),AIRFLOW__CORE__LOAD_EXAMPLES='False',AIRFLOW__DATABASE__SQL_ALCHEMY_CONN=f'sqlite:///{home}/airflow.db',CAPSTONE_EVIDENCE=str(output),CAPSTONE_DBT=str(dbt.resolve()),CAPSTONE_API_URL=f'http://127.0.0.1:{server.server_port}/orders',AIRFLOW_CONN_RETAIL_CAPSTONE=json.dumps({'conn_type':'postgres','host':env['PGHOST'],'port':int(env['PGPORT']),'login':env['PGUSER'],'password':env.get('PGPASSWORD',''),'schema':env['PGDATABASE']}))
    def execute(args,log):
        with (output/log).open('x') as f: subprocess.run(args,cwd=ROOT/'dags',env=env,stdout=f,stderr=subprocess.STDOUT,check=True)
    def query(q):
        with closing(psycopg2.connect('')) as conn,conn.cursor() as cur:
            cur.execute(q); return cur.fetchall()
    code="import json,pendulum,sys; from pathlib import Path; from retail_capstone import capstone_dag; r=capstone_dag.test(logical_date=pendulum.parse(sys.argv[1])); Path(sys.argv[2]).write_text(json.dumps({'runId':r.run_id,'state':str(r.state),'tasks':{x.task_id:str(x.state) for x in r.get_task_instances()}}))"
    results=[]
    try:
        execute([str(Path(sys.executable).with_name('airflow')),'db','migrate'],'db-migrate.log')
        last_report=None
        for i,(name,drop,block,expected) in enumerate([
            ('normal','normal',False,'40.00'),('malformed','malformed',False,'47.00'),
            ('blocked_late','late',True,'47.00'),('late','late',False,'57.00'),('replay','late',False,'57.00')],1):
            env.update(CAPSTONE_DROP=drop,CAPSTONE_BLOCK_PUBLICATION='1' if block else '0')
            statefile=output/(name+'.json'); execute([sys.executable,'-c',code,f'2026-11-{i:02d}T00:00:00Z',str(statefile)],name+'.log'); state=json.loads(statefile.read_text()); tasks=state['tasks']
            assert state['state']==('failed' if block else 'success'),state
            assert tasks['dbt_build']=='success' and tasks['publish_reporting']==('failed' if block else 'success'),state
            report=query('SELECT order_date,order_count,total,publication_run,artifact_directory FROM capstone.reporting ORDER BY order_date'); assert len(report)==1 and str(report[0][2])==expected,report
            if block: assert report==last_report
            # The API order adds5; original file-only expectations remain35/42/52.
            file_total=query("SELECT sum(order_amount) FROM capstone_models.current_orders WHERE source_kind='file'")[0][0]
            assert str(file_total)==('35.00' if name=='normal' else '42.00' if name=='malformed' else '52.00')
            rejects=query('SELECT original_row,reason FROM capstone.rejects ORDER BY source_sha256,source_row')
            assert len(rejects)==(0 if name=='normal' else 1),rejects
            if rejects: assert rejects[0][0]['order_id']=='R103' and rejects[0][0]['quantity']=='oops'
            counts=query('SELECT (SELECT count(*) FROM capstone.accepted_events),(SELECT count(*) FROM capstone.sources),(SELECT count(*) FROM capstone.rejects)')[0]
            results.append({'case':name,**state,'report':[list(map(str,row)) for row in report],'fileTotal':str(file_total),'acceptedEventsSourcesRejects':counts}); last_report=report
        assert results[-1]['acceptedEventsSourcesRejects']==results[-2]['acceptedEventsSourcesRejects']==(5,4,1)
        rows=query('SELECT order_id,quantity,unit_price,order_amount FROM capstone_models.current_orders ORDER BY order_id')
        assert [(x[0],str(x[3])) for x in rows]==[('A200','5.00'),('R100','30.00'),('R101','15.00'),('R102','7.00')],rows
        trace=query("SELECT order_id,quantity,order_amount,source_sha256,source_row,source_kind,ingestion_run,code_sha256 FROM capstone_models.current_orders WHERE order_id='R100'")
        sources=query('SELECT sha256,archived_path FROM capstone.sources ORDER BY sha256')
        for sha,path in sources: assert hashlib.sha256(Path(path).read_bytes()).hexdigest()==sha
        assert trace[0][3]==hashlib.sha256((ROOT/'fixtures/late.csv').read_bytes()).hexdigest()
        for artifact, in query('SELECT DISTINCT artifact_directory FROM capstone.reporting'):
            target=Path(artifact)/'target'
            for name in ('manifest.json','run_results.json'): assert (target/name).is_file()
            assert all(x['status']=='pass' or x['status']=='success' for x in json.loads((target/'run_results.json').read_text())['results'])
        result={'status':'PASS','scope':'local Airflow Dag.test + loopback controlled HTTP API + PostgreSQL + actual dbt; not scheduler/UI/distributed/independent operator','cases':results,'exactCurrentRows':[list(map(str,row)) for row in rows],'r100Lineage':[list(map(str,row)) for row in trace],'apiSha256':hashlib.sha256(raw).hexdigest()}
        (output/'result.json').write_text(json.dumps(result,indent=2)+'\n'); print(json.dumps(result,indent=2)); return result
    finally:
        server.shutdown(); server.server_close(); thread.join()

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('new_evidence_directory',type=Path); p.add_argument('--dbt',required=True,type=Path); a=p.parse_args(); run(a.new_evidence_directory,a.dbt)
