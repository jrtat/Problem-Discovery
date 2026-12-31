@echo off
set "DSH_CASE_PY=C:\Users\jrtat\kcb-venv\Scripts\python.exe"
if not exist "%DSH_CASE_PY%" (
  echo Missing kcb-venv Python: %DSH_CASE_PY% 1>&2
  exit /b 2
)
"%DSH_CASE_PY%" "%~dp0run.py" %*
exit /b %ERRORLEVEL%
