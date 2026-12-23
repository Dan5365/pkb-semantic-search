# Windows launch and reproduction

## Clean installation with Docker Compose

Install Python 3.13 x64, Node.js 22 LTS and Docker Desktop with Compose. Use a dedicated development database. From the repository root in PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-mtr.txt
$env:PKB_DB_PASSWORD = Read-Host 'Local PostgreSQL password'
docker compose up -d
$env:PKB_DATABASE_URL = 'postgresql://pkb:' + [uri]::EscapeDataString($env:PKB_DB_PASSWORD) + '@127.0.0.1:5432/pkb'
python -m services.setup
python -m search_metrics.dataset_validator datasets/synthetic_v1
python -m search_metrics.pilot_demo --index
Push-Location frontend
npm ci
npm run build
Pop-Location
$env:HF_HUB_OFFLINE = '1'
python -m uvicorn services.api:app --host 127.0.0.1 --port 8002
```

The first import downloads pinned weights and replaces the dedicated pilot corpus atomically. Wait for the database to be ready before initialization. Open `http://127.0.0.1:8002/`, `/health` and `/docs`. For test integration, create a separate empty database ending `_test` (e.g. `docker compose exec database createdb -U pkb pkb_test`) and in another terminal set `PKB_TEST_DATABASE_URL` to that database URL using the same local password. Run `python -m pytest -q`. The tests protect the demo database by requiring an empty, explicitly named test database. For browser smoke test, `python tests/browser_mtr.py --browser 'C:\Program Files\Google\Chrome\Application\chrome.exe' --output .mtr-runtime/browser-run`.

Once weights are cached, inference runs with Hugging Face offline mode. Do not ingest private content into the pilot database or commit environment variables. Benchmark only the frozen development split for MTR, using a new output filename.

## Existing portable runtime on the demonstration workstation

The MTR evidence was produced with PostgreSQL 16.16 portable EDB binaries, pgvector 0.8.2 compiled using Visual Studio x64 tools, portable Node.js 22.15.0, and Python 3.13.14. These downloads and databases reside in ignored `.mtr-runtime/`. Local DB is bound to loopback port 55432, user `pkb`, with a disposable trust-auth pilot cluster. Do not use this configuration for real data or network exposure. The database and Uvicorn were left running for local demonstration. If stopped, use:

```powershell
.\.mtr-runtime\pgsql\bin\pg_ctl.exe -D .mtr-runtime\pgdata -l .mtr-runtime\postgres.log -o '-h 127.0.0.1 -p 55432' start
$env:PKB_DATABASE_URL='postgresql://pkb@127.0.0.1:55432/pkb_mtr'
$env:HF_HUB_OFFLINE='1'
.\.venv\Scripts\python.exe -m uvicorn services.api:app --host 127.0.0.1 --port 8002
```

Use `postgresql://pkb@127.0.0.1:55432/pkb_mtr_test` for integration tests only. To rebuild the frontend on this workstation, prepend `.mtr-runtime/node-v22.15.0-win-x64` to PATH and run `npm ci`, `npm run build` inside frontend. For a fresh portable installation, download EDB PostgreSQL 16 binaries from https://www.enterprisedb.com/download-postgresql-binaries and verify the publisher's SHA-256, extract them under `.mtr-runtime`, clone official pgvector tag v0.8.2, set PGROOT to extracted `pgsql` and run `nmake /F Makefile.win` then `nmake /F Makefile.win install` in x64 Native Tools Command Prompt. Initialize an isolated local cluster, create `pkb_mtr` and `pkb_mtr_test`, then use the commands above. Docker is the simpler reproducible path for other team members; Docker itself was not installed/tested on this workstation.

To reproduce the additional browser lifecycle check, start a second API instance on port 8003 with `PKB_DATABASE_URL` set to the empty dedicated `pkb_mtr_test` database, then run `python tests/browser_crud_mtr.py --url http://127.0.0.1:8003 --browser 'C:\Program Files\Google\Chrome\Application\chrome.exe'`. It creates, searches, opens, edits, compares and deletes one synthetic note. Stop the second API afterward.

To rebuild the Word report and burndown from saved evidence, install `python-docx==1.2.0 matplotlib==3.11.2 pillow==13.0.0` and run `python reports/build_mtr.py`. Keep Word closed during generation.
