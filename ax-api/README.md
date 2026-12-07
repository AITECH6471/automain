# AX 현황판 공유 저장 API

192.168.1.199 에서:
```
git pull
cd ax-api
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt
copy .env.example .env   (PG_USER/PG_PW/AX_TOKEN 채우기. DB ax_board 는 미리 생성)
start.bat                (포트 8787)
```
Cloudflare Tunnel: aidb.aitkorea.app → http://localhost:8787
