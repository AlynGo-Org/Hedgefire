@echo off
rem Opens the project's task board (docs/board.md) in the browser and starts its server first if it is not running.
rem The board is served to this PC only, at http://127.0.0.1:6421/.
pwsh -NoProfile -WindowStyle Hidden -File "%~dp0scripts\open-board.ps1" %*
