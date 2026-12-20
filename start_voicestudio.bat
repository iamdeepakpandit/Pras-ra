@echo off
echo ==============================================================
echo Starting VoiceStudio Local AI Speech Engine (debpalash/VoiceStudio)
echo Endpoint: http://127.0.0.1:3900
echo ==============================================================
cd /d "%LOCALAPPDATA%\Programs\VoiceStudio\resources"
tools\uv.exe run --python 3.12 python -m backend.main
pause
