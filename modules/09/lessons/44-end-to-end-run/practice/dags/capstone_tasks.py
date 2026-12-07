"""Bounded local capstone tasks; never configure a production database."""
import csv
import hashlib
import io
import json
import os
import subprocess
import tempfile
import urllib.request
from datetime import date, datetime
from decimal import Decimal
from pathlib import Path
from contextlib import closing

ROOT = Path(__file__).resolve().parents[1]
FIELDS = ['order_id','order_date','quantity','unit_price','updated_at']
MAX = 1024 * 1024


def connect():
    from airflow.providers.postgres.hooks.postgres import PostgresHook
    return PostgresHook(postgres_conn_id='retail_capstone').get_conn()


def prepare():
    with closing(connect()) as conn, conn.cursor() as cur:
        cur.execute('''CREATE SCHEMA IF NOT EXISTS capstone;
        CREATE TABLE IF NOT EXISTS capstone.sources (
          sha256 text PRIMARY KEY, source_kind text NOT NULL, archived_path text NOT NULL);
        CREATE TABLE IF NOT EXISTS capstone.accepted_events (
          source_sha256 text REFERENCES capstone.sources(sha256), source_row integer,
          order_id text NOT NULL, order_date date NOT NULL, quantity integer NOT NULL,
          unit_price numeric(10,2) NOT NULL, updated_at timestamptz NOT NULL,
          source_kind text NOT NULL, ingestion_run text NOT NULL, code_sha256 text NOT NULL,
          PRIMARY KEY(source_sha256,source_row));
        CREATE TABLE IF NOT EXISTS capstone.rejects (
          source_sha256 text REFERENCES capstone.sources(sha256), source_row integer,
          original_row jsonb NOT NULL, reason text NOT NULL, PRIMARY KEY(source_sha256,source_row));
        CREATE TABLE IF NOT EXISTS capstone.reporting (
          order_date date PRIMARY KEY, order_count bigint NOT NULL, total numeric(14,2) NOT NULL,
          publication_run text NOT NULL, artifact_directory text NOT NULL);''')
        conn.commit()


def immutable(path, raw):
    # Only publish a complete file. Never replace previously archived bytes.
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as f:
        tmp=Path(f.name)
        try:
            f.write(raw); f.flush(); os.fsync(f.fileno()); f.close()
            try: os.link(tmp,path)
            except FileExistsError:
                if path.read_bytes()!=raw: raise ValueError('Archive hash collision or corruption')
        finally: tmp.unlink(missing_ok=True)


def ingest(kind, run_id):
    if kind=='file':
        name=os.environ['CAPSTONE_DROP']
        if name not in ('normal','malformed','late'): raise ValueError('Unknown controlled drop')
        with (ROOT/'fixtures'/(name+'.csv')).open('rb') as f: raw=f.read(MAX+1)
    else:
        url=os.environ['CAPSTONE_API_URL']
        if not url.startswith('http://127.0.0.1:'): raise ValueError('Only local controlled API allowed')
        with urllib.request.urlopen(url,timeout=5) as f: raw=f.read(MAX+1)
    if len(raw)>MAX: raise ValueError('Source exceeds lab bound')
    sha=hashlib.sha256(raw).hexdigest(); archive=Path(os.environ['CAPSTONE_EVIDENCE'])/'landing'/(kind+'-'+sha)
    immutable(archive,raw)
    if kind=='file':
        reader=csv.DictReader(io.StringIO(raw.decode('utf-8'),newline=''),strict=True)
        if reader.fieldnames!=FIELDS: raise ValueError('Wrong CSV contract')
        rows=list(reader)
    else:
        data=json.loads(raw)
        if set(data)!= {'records'} or not isinstance(data['records'],list): raise ValueError('Wrong API envelope')
        rows=data['records']
    code=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    with closing(connect()) as conn, conn.cursor() as cur:
        cur.execute('INSERT INTO capstone.sources VALUES (%s,%s,%s) ON CONFLICT DO NOTHING',(sha,kind,str(archive)))
        for n,row in enumerate(rows,1):
            try:
                if not isinstance(row,dict) or set(row)!=set(FIELDS) or any(not isinstance(x,str) for x in row.values()): raise ValueError('row width or field type')
                key=row['order_id']; day=date.fromisoformat(row['order_date']); stamp=datetime.fromisoformat(row['updated_at'].replace('Z','+00:00'))
                q=int(row['quantity']); price=Decimal(row['unit_price'])
                if not key or key.strip()!=key or len(key)>64 or not 1<=q<=10000 or not price.is_finite() or not 0<=price<=Decimal('99999999.99') or price!=price.quantize(Decimal('.01')) or stamp.utcoffset() is None: raise ValueError('invalid key, quantity, price or timezone')
                cur.execute('INSERT INTO capstone.accepted_events VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s) ON CONFLICT DO NOTHING',(sha,n,key,day,q,price,stamp,kind,run_id,code))
            except (ValueError,ArithmeticError) as e:
                cur.execute('INSERT INTO capstone.rejects VALUES (%s,%s,%s::jsonb,%s) ON CONFLICT DO NOTHING',(sha,n,json.dumps(row),str(e)))
        conn.commit()
    return sha


def build(run_id):
    # Separate dbt interpreter avoids Airflow/dbt dependency conflicts.
    out=Path(os.environ['CAPSTONE_EVIDENCE'])/'builds'/run_id
    out.mkdir(parents=True,exist_ok=False)
    command=[os.environ['CAPSTONE_DBT'],'build','--project-dir',str(ROOT/'dbt'),'--profiles-dir',str(ROOT/'dbt/profiles'),'--target-path',str(out/'target'),'--log-path',str(out/'logs')]
    with (out/'build.log').open('x') as log:
        subprocess.run(command,check=True,stdout=log,stderr=subprocess.STDOUT)
    return str(out)


def publish(run_id,artifact):
    if os.environ.get('CAPSTONE_BLOCK_PUBLICATION')=='1': raise RuntimeError('Injected publication gate failure')
    with closing(connect()) as conn, conn.cursor() as cur:
        # Candidate tables are replaced by dbt; only this gated task updates delivery.
        cur.execute('DELETE FROM capstone.reporting')
        cur.execute('INSERT INTO capstone.reporting SELECT order_date,order_count,total,%s,%s FROM capstone_models.candidate_daily',(run_id,artifact))
        conn.commit()
