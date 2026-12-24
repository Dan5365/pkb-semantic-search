param(
    [Parameter(Position = 0)]
    [ValidateSet(
        'help', 'setup', 'start', 'run', 'install',
        'db-up', 'db-down', 'init-db', 'index',
        'build-frontend', 'dev-frontend', 'api', 'test', 'benchmark'
    )]
    [string]$Target = 'help'
)

$ErrorActionPreference = 'Stop'
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $Root

$VenvPython = Join-Path $Root '.venv\Scripts\python.exe'
$Port = if ($env:PORT) { $env:PORT } else { '8002' }
$HostAddr = if ($env:HOST) { $env:HOST } else { '127.0.0.1' }

function Load-DotEnv {
    $envFile = Join-Path $Root '.env'
    if (Test-Path $envFile) {
        Get-Content $envFile | ForEach-Object {
            $line = $_.Trim()
            if (-not $line -or $line.StartsWith('#')) { return }
            $parts = $line.Split('=', 2)
            if ($parts.Count -eq 2) {
                $name = $parts[0].Trim()
                $val = $parts[1].Trim().Trim('"').Trim("'")
                if (-not [Environment]::GetEnvironmentVariable($name, 'Process')) {
                    [Environment]::SetEnvironmentVariable($name, $val, 'Process')
                }
            }
        }
    }
}

function Ensure-DbEnv {
    Load-DotEnv
    if (-not $env:PKB_DB_PASSWORD) {
        if (-not (Test-Path (Join-Path $Root '.env'))) {
            Write-Host "File .env not found. Create it from .env.example:" -ForegroundColor Yellow
            Write-Host "  Copy-Item .env.example .env" -ForegroundColor Cyan
        }
        throw "PKB_DB_PASSWORD is not set. Set it in .env or `$env:PKB_DB_PASSWORD."
    }
    $escaped = [uri]::EscapeDataString($env:PKB_DB_PASSWORD)
    if (-not $env:PKB_DATABASE_URL) {
        $env:PKB_DATABASE_URL = "postgresql://pkb:$escaped@127.0.0.1:5432/pkb"
    }
    if (-not $env:PKB_TEST_DATABASE_URL) {
        $env:PKB_TEST_DATABASE_URL = "postgresql://pkb:$escaped@127.0.0.1:5432/pkb_test"
    }
}

function Invoke-Checked {
    param([scriptblock]$Command)
    & $Command
    if ($LASTEXITCODE -ne 0) {
        throw "Command failed with exit code $LASTEXITCODE"
    }
}

function Wait-Db {
    Write-Host "Waiting for PostgreSQL to accept connections..." -ForegroundColor Cyan
    for ($i = 0; $i -lt 30; $i++) {
        docker compose exec -T database pg_isready -U pkb -d pkb 2>$null | Out-Null
        if ($LASTEXITCODE -eq 0) {
            Write-Host "PostgreSQL is ready." -ForegroundColor Green
            return
        }
        Start-Sleep -Seconds 1
    }
    throw "PostgreSQL did not become ready within 30 seconds."
}

function Step-Install {
    if (-not (Test-Path $VenvPython)) {
        Write-Host "Creating .venv..." -ForegroundColor Cyan
        Invoke-Checked { python -m venv .venv }
    }
    Write-Host "Installing Python dependencies..." -ForegroundColor Cyan
    Invoke-Checked { & $VenvPython -m pip install -r requirements-mtr.txt }

    Write-Host "Installing frontend dependencies..." -ForegroundColor Cyan
    Push-Location (Join-Path $Root 'frontend')
    try {
        Invoke-Checked { npm ci }
    } finally {
        Pop-Location
    }
}

function Step-DbUp {
    Ensure-DbEnv
    Write-Host "Starting PostgreSQL (pgvector)..." -ForegroundColor Cyan
    Invoke-Checked { docker compose up -d }
    Wait-Db
}

function Step-DbDown {
    Load-DotEnv
    Invoke-Checked { docker compose down }
}

function Step-InitDb {
    Ensure-DbEnv
    Write-Host "Initializing database schema..." -ForegroundColor Cyan
    Invoke-Checked { & $VenvPython -m services.setup }
}

function Step-Index {
    Ensure-DbEnv
    Write-Host "Validating dataset..." -ForegroundColor Cyan
    Invoke-Checked { & $VenvPython -m search_metrics.dataset_validator datasets/synthetic_v1 }
    Write-Host "Indexing pilot corpus..." -ForegroundColor Cyan
    Invoke-Checked { & $VenvPython -m search_metrics.pilot_demo --index }
}

function Step-BuildFrontend {
    Write-Host "Building React frontend..." -ForegroundColor Cyan
    Push-Location (Join-Path $Root 'frontend')
    try {
        if (-not (Test-Path 'node_modules')) {
            Invoke-Checked { npm ci }
        }
        Invoke-Checked { npm run build }
    } finally {
        Pop-Location
    }
}

function Step-DevFrontend {
    Push-Location (Join-Path $Root 'frontend')
    try {
        if (-not (Test-Path 'node_modules')) {
            Invoke-Checked { npm ci }
        }
        Invoke-Checked { npm run dev }
    } finally {
        Pop-Location
    }
}

function Step-Api {
    Ensure-DbEnv
    Write-Host "Starting API + UI on http://${HostAddr}:${Port}/ ..." -ForegroundColor Green
    Invoke-Checked { & $VenvPython -m uvicorn services.api:app --host $HostAddr --port $Port }
}

function Step-Test {
    Step-DbUp
    docker compose exec -T database createdb -U pkb pkb_test 2>$null | Out-Null
    Write-Host "Running pytest..." -ForegroundColor Cyan
    Invoke-Checked { & $VenvPython -m pytest -q }
}

function Step-Benchmark {
    Ensure-DbEnv
    Invoke-Checked { & $VenvPython -m search_metrics.benchmark --split dev --output pilot-dev.json }
}

function Show-Help {
    @"
PKB Semantic Search - Windows PowerShell helper (.\make.ps1 <target>)

Usage:
  .\make.ps1 setup           Full first-time setup (venv, deps, DB, schema, index, frontend build)
  .\make.ps1 start           Start PostgreSQL and run API + UI on http://${HostAddr}:${Port}
  .\make.ps1 run             Alias for start
  .\make.ps1 install         Create .venv and install Python + frontend dependencies
  .\make.ps1 db-up           Start PostgreSQL (pgvector) via Docker Compose and wait until ready
  .\make.ps1 db-down         Stop Docker Compose services
  .\make.ps1 init-db         Initialize database schema (services.setup)
  .\make.ps1 index           Validate synthetic_v1 dataset and index corpus
  .\make.ps1 build-frontend  Build React frontend into frontend/dist
  .\make.ps1 dev-frontend    Run Vite dev server on http://127.0.0.1:5173
  .\make.ps1 api             Run FastAPI server only
  .\make.ps1 test            Ensure pkb_test DB exists and run pytest
  .\make.ps1 benchmark       Run dev-split benchmark into pilot-dev.json

First time:
  Copy-Item .env.example .env
  .\make.ps1 setup
  .\make.ps1 start
"@
}

switch ($Target) {
    'help'           { Show-Help }
    'install'        { Step-Install }
    'db-up'          { Step-DbUp }
    'db-down'        { Step-DbDown }
    'init-db'        { Step-InitDb }
    'index'          { Step-Index }
    'build-frontend' { Step-BuildFrontend }
    'dev-frontend'   { Step-DevFrontend }
    'api'            { Step-Api }
    'setup'          { Step-Install; Step-DbUp; Step-InitDb; Step-Index; Step-BuildFrontend }
    'start'          { Step-DbUp; Step-Api }
    'run'            { Step-DbUp; Step-Api }
    'test'           { Step-Test }
    'benchmark'      { Step-Benchmark }
}
