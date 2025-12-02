@echo off
REM Batch wrapper to run the visualization using py -3
SET SCRIPT_DIR=%~dp0
py -3 "%SCRIPT_DIR%netflix_visualization.py"
