@echo off
python -B "%~dp0src\cli.py" %*
exit /b %errorlevel%
