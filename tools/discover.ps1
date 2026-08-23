# Run from PowerShell (not WSL) so it's on the real network, not WSL2's NAT'd virtual one:
#   cd C:\Users\jimso\Desktop\Dev\personal\securityCams
#   .\tools\discover.ps1

$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root

if (-not (Test-Path ".venv-win")) {
    py -m venv .venv-win
}

.\.venv-win\Scripts\pip.exe install -q -r requirements.txt
.\.venv-win\Scripts\python.exe tools\discover.py
