@echo off
setlocal ENABLEDELAYEDEXPANSION
title Balance 2025 - 1 Click Start (Windows)

echo ==== Balance 2025 - Starting (Windows) ====

REM Check Docker Desktop
where docker >NUL 2>&1
if %ERRORLEVEL% NEQ 0 (
  echo [ERROR] Docker is not installed or not in PATH. Please install Docker Desktop and retry.
  pause
  exit /b 1
)

REM Ensure Docker is running
docker info >NUL 2>&1
if %ERRORLEVEL% NEQ 0 (
  echo [INFO] Attempting to start Docker Desktop...
  start "" "C:\Program Files\Docker\Docker\Docker Desktop.exe"
  echo Waiting for Docker to be ready...
  for /l %%x in (1, 1, 60) do (
    timeout /t 2 >NUL
    docker info >NUL 2>&1 && goto :docker_ready
  )
  echo [ERROR] Docker did not become ready. Please start Docker Desktop and retry.
  pause
  exit /b 1
)
:docker_ready

REM Bring up backend
pushd balance-superdesk-backend
echo [INFO] Starting backend containers...
docker compose pull
docker compose up -d mongo redis elasticsearch superdesk-server superdesk-client
if %ERRORLEVEL% NEQ 0 (
  echo [ERROR] Failed to start backend containers.
  popd
  pause
  exit /b 1
)

REM First-time import if needed
echo [INFO] Running first-time import if database is empty...
powershell -NoProfile -ExecutionPolicy Bypass -File ..\tools\run_first_time_import.ps1

echo [INFO] Building and starting frontend container...
docker compose up -d --build balance-frontend
popd

REM Open browsers
echo [INFO] Opening browser tabs...
start "" http://localhost:3000
start "" http://localhost:8080

echo ==== Balance 2025 - Started ====
exit /b 0


