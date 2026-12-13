@echo off
pushd "%~dp0..\.." || exit /b 1
".venv\Scripts\python.exe" -m scripts.web.serve_forest_planner --port 0 --open-browser
set "atlas_exit=%errorlevel%"
popd
if not "%atlas_exit%"=="0" pause
exit /b %atlas_exit%
