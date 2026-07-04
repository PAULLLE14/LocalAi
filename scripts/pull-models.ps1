param(
    [ValidateSet("Fast", "Standard", "Heavy")]
    [string]$Profile = "Standard"
)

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

$profiles = @{
    Fast = @(
        "qwen2.5-coder:7b"
    )
    Standard = @(
        "qwen2.5-coder:14b",
        "qwen2.5-coder:7b",
        "deepseek-r1:8b"
    )
    Heavy = @(
        "qwen2.5-coder:14b",
        "deepseek-r1:8b",
        "llama3.1:8b"
    )
}

$models = $profiles[$Profile]

foreach ($model in $models) {
    Write-Host "[PULL] $model"
    & $ollama pull $model
}

Write-Host "Fertig. Installierte Modelle:"
& $ollama list
