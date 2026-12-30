@echo off
title Plano AI Engineer 2027 - PWA + Sync Tailscale
cd /d "%~dp0"
where python >nul 2>&1
if errorlevel 1 (
  echo [ERRO] Python nao encontrado no PATH.
  pause
  exit /b 1
)
python "%~dp0server.py" --host 127.0.0.1 --port 18765 --open
if errorlevel 1 (
  echo.
  echo [ERRO] O servidor encerrou com erro. Veja a mensagem acima.
  pause
)
