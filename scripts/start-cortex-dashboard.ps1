$ErrorActionPreference = "Stop"
$pythonExe = "C:\Users\Paul\AppData\Local\Programs\Python\Python311\python.exe"
$serverScript = "C:\Local AI\dashboard\server.py"

# Nicht doppelt starten, falls schon aktiv
try {
    $resp = Invoke-WebRequest -Uri "http://localhost:8090" -UseBasicParsing -TimeoutSec 2
    Write-Host "Cortex Dashboard laeuft bereits."
    exit 0
} catch {}

Start-Process -FilePath $pythonExe -ArgumentList "`"$serverScript`"" -WorkingDirectory "C:\Local AI\dashboard" -WindowStyle Hidden
Write-Host "Cortex Dashboard gestartet: http://localhost:8090"
