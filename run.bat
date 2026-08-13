@echo off
title ABSENSI SISWA MAPEL MATEMATIKA - HTTP LOKAL
cd /d "%~dp0"

if not exist venv (
    echo Membuat virtual environment...
    py -m venv venv
)

echo Memasang library...
".\venv\Scripts\python.exe" -m pip install -r requirements.txt

echo.
echo Menjalankan ABSENSI SISWA MAPEL MATEMATIKA...
echo Komputer : http://127.0.0.1:5001
echo HP lokal : http://IP-KOMPUTER:5001
echo Contoh   : http://172.20.10.5:5001
echo.
".\venv\Scripts\python.exe" app.py
pause
