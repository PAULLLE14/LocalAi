$ErrorActionPreference = "SilentlyContinue"

$obsidianExe = Join-Path $env:LOCALAPPDATA "Obsidian\Obsidian.exe"
$claudeExe = Join-Path $env:LOCALAPPDATA "Programs\claude\Claude.exe"

if (Test-Path $obsidianExe) {
    Start-Process $obsidianExe
} else {
    Write-Host "Obsidian nicht gefunden."
}

if (Test-Path $claudeExe) {
    Start-Process $claudeExe
} else {
    Write-Host "Claude Desktop nicht gefunden."
}
