"""AX 현황판 공유 저장 API: 키(gearmap-v3 등) → JSON 한 덩어리. 마지막 저장이 이김."""
import os
import psycopg2
from fastapi import FastAPI, Header, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse

for ln in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '.env'), encoding='utf-8'):
    k, _, v = ln.strip().partition('=')
    if k and not k.startswith('#'): os.environ.setdefault(k, v)
E_ = os.environ
KEYS = {'gearmap-v3', 'ax-ai-v3', 'ax-plan-v3', 'ax-fx-v2'}

def db():
    return psycopg2.connect(host=E_['PG_HOST'], port=int(E_['PG_PORT']), user=E_['PG_USER'], password=E_['PG_PW'],
                            dbname=E_['PG_DB'], connect_timeout=5, client_encoding='UTF8')

with db() as c, c.cursor() as cur:
    cur.execute("CREATE TABLE IF NOT EXISTS kv(k text PRIMARY KEY, v text NOT NULL, updated_at timestamptz NOT NULL DEFAULT now())")

app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=['https://aitech6471.github.io'], allow_methods=['GET', 'PUT'], allow_headers=['*'])

@app.get('/', include_in_schema=False)
def home():
    return FileResponse(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'AX_업무현황판.html'), headers={'Cache-Control': 'no-cache'})

def auth(t):
    if t != E_['AX_TOKEN']: raise HTTPException(401)

@app.get('/api/kv')
def all_(x_token: str = Header('')):
    auth(x_token)
    with db() as c, c.cursor() as cur:
        cur.execute('SELECT k,v FROM kv')
        return dict(cur.fetchall())

@app.put('/api/kv/{k}')
async def put(k: str, req: Request, x_token: str = Header('')):
    auth(x_token)
    if k not in KEYS: raise HTTPException(404)
    v = (await req.body()).decode('utf-8')
    with db() as c, c.cursor() as cur:
        cur.execute('INSERT INTO kv(k,v) VALUES(%s,%s) ON CONFLICT(k) DO UPDATE SET v=EXCLUDED.v, updated_at=now()', (k, v))
    return {'ok': True}
