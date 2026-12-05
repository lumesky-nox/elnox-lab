@echo off
setlocal
if not defined ELNOX_PYTHON (
    echo Set ELNOX_PYTHON to the absolute path of a trusted Python executable. 1>&2
    exit /b 2
)
"%ELNOX_PYTHON%" -I -S -B "%~dp0elnox_distribution.py" install %*
exit /b %ERRORLEVEL%
