@echo off
echo Starting Real-Time Stock Market Dashboard...
cd /d "%~dp0"
python -m streamlit run app.py --server.headless false
pause

