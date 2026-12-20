@echo off
rem One-click build of the 11-map collection: compile, validate, floor plans, UE5 build, capture, verify.
rem Close Unreal Editor first. Extra arguments are passed through, e.g.:
rem   build_maps.bat 03_observatory        just one map
rem   build_maps.bat --capture-only        re-export the UE captures only
cd /d "%~dp0"
python tools\greybox\run_ue_build.py %*
echo.
if errorlevel 1 (echo Finished with problems - see above.) else (echo All maps built and verified.)
pause
