$ErrorActionPreference = "Stop"

function Resolve-Ollama {
    $cmd = Get-Command ollama -ErrorAction SilentlyContinue
    if ($cmd) { return $cmd.Source }

    $candidates = @(
        "$env:LOCALAPPDATA\Programs\Ollama\ollama.exe",
        "$env:USERPROFILE\AppData\Local\Programs\Ollama\ollama.exe",
        "C:\Program Files\Ollama\ollama.exe"
    )

    foreach ($path in $candidates) {
        if (Test-Path $path) { return $path }
    }

    throw "Ollama wurde nicht gefunden. Bitte zuerst ./scripts/install-deps.ps1 ausfuehren."
}

$ollama = Resolve-Ollama

Write-Host "Pruefe Ollama..."
$null = & $ollama list
if ($LASTEXITCODE -ne 0) {
    Write-Host "Starte ollama serve im Vordergrund..."
    & $ollama serve
    exit $LASTEXITCODE
}

Write-Host "Ollama ist erreichbar."
