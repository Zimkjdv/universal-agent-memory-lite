@echo off
setlocal EnableExtensions DisableDelayedExpansion
set "UAML_ROOT=%~dp0..\.."
set "UAML_PYTHON=%UAML_ROOT%\.venv\Scripts\python.exe"
if not exist "%UAML_PYTHON%" (
    echo The project .venv is missing. See docs\guides\INSTALL.md.
    pause
    exit /b 1
)
"%UAML_PYTHON%" -I "%UAML_ROOT%\scripts\web_ui.py" stop
if errorlevel 1 (
    pause
    exit /b 1
)
