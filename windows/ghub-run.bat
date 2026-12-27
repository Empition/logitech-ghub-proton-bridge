@echo off
rem Starts both parts of G HUB from ONE file. Two umu-run commands would put them in two containers,
rem and then G HUB's window stays empty ("launch-failed", exit code 39).
cd /d "C:\Program Files\LGHUB"
start "" lghub_agent.exe
ping -n 9 127.0.0.1 >nul
if exist C:\ghub-proton-bridge\no.window goto wait
:show
start "" lghub.exe --disable-gpu --disable-gpu-sandbox --disable-features=RendererAppContainer,WinSboxNoFakeGdiInit,WinSboxZeroAppShim
:wait
ping -n 3 127.0.0.1 >nul
for %%f in (C:\ghub-proton-bridge\*.start) do (
  del "%%f"
  start "" "C:\ghub-proton-bridge\%%~nf.exe"
)
if not exist C:\ghub-proton-bridge\show.window goto wait
del C:\ghub-proton-bridge\show.window
goto show
