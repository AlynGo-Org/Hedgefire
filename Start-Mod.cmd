@echo off
python "%~dp0scripts\launch-mod.py" %*
if errorlevel 1 pause
