@echo off
rem setup_go2air.bat - double-click: runs setup_go2air.ps1 (installs the Go2 Air repos + Python packages).
rem Author: Emma L. D. Lieker, 2026-12-11, Version 1.0.0
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0setup_go2air.ps1"
pause
