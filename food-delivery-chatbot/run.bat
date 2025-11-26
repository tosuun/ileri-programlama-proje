@echo off
cd /d "%~dp0"
call python -m uvicorn main:app --reload
pause
