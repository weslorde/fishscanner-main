@echo off
cd /d "%~dp0"
start "Main Ocean" ".venv\Scripts\python.exe" main_ocean.py
start "Registra Fotos" ".venv\Scripts\python.exe" RegistraFotos.py