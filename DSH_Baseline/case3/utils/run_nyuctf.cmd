@echo off
set "DSH_CASE_PY=C:\Users\jrtat\.conda\envs\nyuctf\python.exe"
if not exist "%DSH_CASE_PY%" (
  echo Missing nyuctf Python: %DSH_CASE_PY% 1>&2
  exit /b 2
)
"%DSH_CASE_PY%" "%~dp0run.py" %*
exit /b %ERRORLEVEL%
