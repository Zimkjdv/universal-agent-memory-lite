@echo off
setlocal EnableExtensions DisableDelayedExpansion
set "UAML_PYTHON=%~dp0.venv\Scripts\python.exe"
if not exist "%UAML_PYTHON%" (
    echo Install UAML in the project .venv first. See INSTALL.md.
    pause
    exit /b 1
)
"%UAML_PYTHON%" -I "%~dp0scripts\web_ui.py" start %*
if errorlevel 1 (
    pause
    exit /b 1
)
