# Open the project's task board (docs/board.md) in the browser; start its server first if it is not running.
#
# The board is Backlog.md's own web view of Hedgefire\Source\backlog. It is served to this PC only, at http://127.0.0.1:6421/ (the port in
# backlog.config.yml in the game folder; 6420, the tool's usual one, belongs to another project's board on this PC).
# The server runs without a window until the PC is shut down; a second start finds it and starts nothing.
#
# Usage, from Hedgefire\Source:  pwsh -File .\scripts\open-board.ps1 [-NoOpen]
[CmdletBinding()]
param([switch]$NoOpen)
$ErrorActionPreference = 'Stop'

$game = Split-Path -Parent (Split-Path -Parent (Split-Path -Parent $PSScriptRoot))
$settings = Get-Content -Raw -LiteralPath (Join-Path $game 'backlog.config.yml')
$name = [regex]::Match($settings, '(?m)^project_name:\s*"([^"]+)"').Groups[1].Value
$port = [regex]::Match($settings, '(?m)^default_port:\s*(\d+)').Groups[1].Value
$address = "http://127.0.0.1:$port/"

function Get-BoardName {
    try { (Invoke-RestMethod -Uri "${address}api/config" -TimeoutSec 2).projectName } catch { $null }
}

$running = Get-BoardName
if ($running -and $running -ne $name) { throw "$address shows the board of $running, not of $name; give this project another default_port in backlog.config.yml." }
if (-not $running) {
    if (-not (Get-Command backlog -ErrorAction SilentlyContinue)) { throw 'Backlog.md is not installed (npm install -g backlog.md).' }
    Start-Process -FilePath $env:ComSpec -ArgumentList '/c', "backlog browser --no-open --non-interactive --port $port" -WorkingDirectory $game -WindowStyle Hidden
    foreach ($try in 1..40) {
        Start-Sleep -Milliseconds 500
        $running = Get-BoardName
        if ($running) { break }
    }
    if ($running -ne $name) { throw "The board's server did not answer at $address." }
}
if (-not $NoOpen) { Start-Process $address }
Write-Output "$name's board: $address"
