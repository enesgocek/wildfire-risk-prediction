@echo off
pushd "%~dp0..\.."
".venv\Scripts\python.exe" "scripts\web\serve_research_site.py" --port 8765
popd
pause
