@echo off
cd /d "%~dp0"

echo Checking if IMO Messenger is running...
tasklist /FI "IMAGENAME eq ImoDesktopApp.exe" 2>NUL | find /I /N "ImoDesktopApp.exe">NUL
if "%ERRORLEVEL%"=="0" (
    echo IMO is already running.
) else (
    echo Starting IMO Messenger...
    REM Using the Start Menu Shortcut as requested - Robust across updates
    start "" "C:\Users\Mark\AppData\Roaming\Microsoft\Windows\Start Menu\Programs\Imo Messenger\Imo Messenger.lnk"
    timeout /t 5
)

echo Starting IMO Overlay...
python main.py
exit
