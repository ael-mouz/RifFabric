@echo off
rem Windows entry point for the project's Makefile shortcuts.
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0automation\make.ps1" %*
exit /b %errorlevel%
