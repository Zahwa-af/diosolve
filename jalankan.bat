@echo off
REM Jalankan DioSolve di Windows dengan sekali klik.
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo Membuat virtual environment...
  python -m venv .venv || goto :error
)
echo Memasang dependensi...
".venv\Scripts\python.exe" -m pip install -q -r requirements.txt || goto :error
echo Membuka http://127.0.0.1:5000 ...
start "" cmd /c "timeout /t 3 >nul & start http://127.0.0.1:5000"
".venv\Scripts\python.exe" app.py
goto :eof
:error
echo Gagal menyiapkan aplikasi. Pastikan Python 3.9 atau lebih baru sudah terpasang.
pause
