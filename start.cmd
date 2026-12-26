@echo off
setlocal
cd /d "%~dp0"
if not defined PKB_PORT set PKB_PORT=8002

docker info >nul 2>&1
if errorlevel 1 (
  echo Docker is not running. Open Docker Desktop, wait until its engine is running, then try again.
  pause
  exit /b 1
)

echo Starting the site. The first start downloads a few gigabytes and can take a while.
docker compose -f compose.demo.yaml up -d --build --wait
if errorlevel 1 (
  echo The site did not start. Its last messages:
  docker compose -f compose.demo.yaml logs --tail 40
  pause
  exit /b 1
)

echo Ready: http://localhost:%PKB_PORT%
start "" "http://localhost:%PKB_PORT%"
