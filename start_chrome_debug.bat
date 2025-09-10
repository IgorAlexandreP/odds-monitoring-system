@echo off
echo Iniciando Chrome com debug habilitado...
echo.
echo IMPORTANTE:
echo 1. Feche todas as abas do Chrome antes de executar
echo 2. Faça login nas casas de apostas
echo 3. Execute o script python chrome_connected.py
echo.

"C:\Program Files\Google\Chrome\Application\chrome.exe" --remote-debugging-port=9222 --user-data-dir="C:/temp/chrome_debug"

pause
