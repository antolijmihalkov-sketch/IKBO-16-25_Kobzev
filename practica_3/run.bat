@echo off
python -B "%~dp0run.py" %*
exit /b %errorlevel%
