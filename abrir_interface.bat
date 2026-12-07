@echo off
cd /d "%~dp0"
set OPENBLAS_NUM_THREADS=1
python abrir_interface.py
pause
