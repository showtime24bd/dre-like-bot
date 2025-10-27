@echo off

:: Run main.py in background (no CMD window)
start "" "C:\Users\Admin\AppData\Local\Programs\Python\Python314\pythonw.exe" "main.py"

:: Run web_dashboard.py in background (no CMD window)
start "" "C:\Users\Admin\AppData\Local\Programs\Python\Python314\pythonw.exe" web_dashboard.py"
