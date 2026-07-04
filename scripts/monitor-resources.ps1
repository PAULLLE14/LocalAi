param(
    [int]$IntervalSeconds = 5
)

Write-Host "== Local AI Ressourcen-Monitor (Ctrl+C zum Beenden) =="

function Get-VramInfo {
    try {
        $raw = & nvidia-smi --query-gpu=name,memory.used,memory.total,utilization.gpu,temperature.gpu --format=csv,noheader,nounits 2>$null
        if ($raw) {
            $parts = $raw -split ","
            [PSCustomObject]@{
                GPU        = $parts[0].Trim()
                VRAM_Used  = "$($parts[1].Trim()) MB"
                VRAM_Total = "$($parts[2].Trim()) MB"
                GPU_Last   = "$($parts[3].Trim()) %"
                Temp       = "$($parts[4].Trim()) C"
            }
        }
    } catch {
        return $null
    }
}

while ($true) {
    $ts = Get-Date -Format "HH:mm:ss"
    Write-Host "`n[$ts]"

    $vram = Get-VramInfo
    if ($vram) {
        Write-Host ("GPU: {0} | VRAM: {1} / {2} | Auslastung: {3} | Temp: {4}" -f $vram.GPU, $vram.VRAM_Used, $vram.VRAM_Total, $vram.GPU_Last, $vram.Temp)
    } else {
        Write-Host "nvidia-smi nicht verfuegbar (Treiber pruefen)."
    }

    $os = Get-CimInstance Win32_OperatingSystem
    $ramUsedGB  = [math]::Round(($os.TotalVisibleMemorySize - $os.FreePhysicalMemory) / 1MB, 1)
    $ramTotalGB = [math]::Round($os.TotalVisibleMemorySize / 1MB, 1)
    Write-Host ("RAM: {0} GB / {1} GB" -f $ramUsedGB, $ramTotalGB)

    $ollamaProc = Get-Process -Name "ollama*" -ErrorAction SilentlyContinue
    if ($ollamaProc) {
        $ollamaProc | ForEach-Object {
            $mb = [math]::Round($_.WorkingSet64 / 1MB, 0)
            Write-Host ("Ollama-Prozess (PID $($_.Id)): $mb MB RAM")
        }
    } else {
        Write-Host "Ollama-Prozess laeuft aktuell nicht."
    }

    try {
        $tags = Invoke-RestMethod -Uri "http://localhost:11434/api/tags" -TimeoutSec 2
        $loaded = $tags.models | ForEach-Object { $_.name }
        if ($loaded) {
            Write-Host ("Verfuegbare Modelle: {0}" -f ($loaded -join ", "))
        }
    } catch {
        Write-Host "Ollama-API nicht erreichbar."
    }

    Start-Sleep -Seconds $IntervalSeconds
}
