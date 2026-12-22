@echo off
chcp 65001 >nul
title EV-Cockpit
cd /d "%~dp0"

echo.
echo   ============================================================
echo     EV-Cockpit wird gestartet ...
echo.
echo     Gleich oeffnet sich dein Browser von selbst.
echo     Passiert nichts? Dann tippe im Browser:  http://127.0.0.1:8099
echo.
echo     Zum Beenden: dieses schwarze Fenster einfach schliessen.
echo   ============================================================
echo.

python\python.exe evcockpit.py

echo.
echo   EV-Cockpit wurde beendet.
echo   Falls oben eine Fehlermeldung steht: bitte abfotografieren
echo   und an office@photo-aigner.at schicken.
echo.
pause
