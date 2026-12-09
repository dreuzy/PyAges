# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [string]$CurrentOutput,

    [Parameter(Mandatory = $true)]
    [int]$CurrentPid,

    [Parameter(Mandatory = $true)]
    [string]$Python,

    [Parameter(Mandatory = $true)]
    [string]$Campaign,

    [Parameter(Mandatory = $true)]
    [string]$Source,

    [Parameter(Mandatory = $true)]
    [string]$Output,

    [ValidateRange(6, 9)]
    [int]$Workers = 8,

    [ValidateRange(2, 300)]
    [int]$PollSeconds = 5
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

$currentOutputPath = [System.IO.Path]::GetFullPath($CurrentOutput)
$outputPath = [System.IO.Path]::GetFullPath($Output)
$completeMarker = Join-Path $currentOutputPath "COMPLETE.marker"
$progressPath = Join-Path $currentOutputPath "progress.json"
$pilotProtocolPath = Join-Path $outputPath "protocol.json"
$launcherPath = Join-Path $PSScriptRoot "launch_usgs_tempered_ess_extension.ps1"
$logDirectory = Join-Path $outputPath "logs"
$chainLogPath = Join-Path $logDirectory "chain.log"
$failurePath = Join-Path $outputPath "CHAIN_FAILED.json"

New-Item -ItemType Directory -Force -Path $logDirectory | Out-Null

function Write-ChainLog {
    param([Parameter(Mandatory = $true)][string]$Message)

    $line = "{0} {1}" -f (Get-Date).ToString("o"), $Message
    Add-Content -LiteralPath $chainLogPath -Value $line -Encoding UTF8
}

function Stop-WithFailure {
    param([Parameter(Mandatory = $true)][string]$Message)

    Write-ChainLog "ERROR: $Message"
    @{
        failed_at = (Get-Date).ToString("o")
        message = $Message
        current_output = $currentOutputPath
        output = $outputPath
    } | ConvertTo-Json | Set-Content -LiteralPath $failurePath -Encoding UTF8
    exit 2
}

Write-ChainLog "Watcher started; waiting for $completeMarker (PID $CurrentPid)."

while (-not (Test-Path -LiteralPath $completeMarker -PathType Leaf)) {
    $currentProcess = Get-Process -Id $CurrentPid -ErrorAction SilentlyContinue
    if ($null -eq $currentProcess) {
        Stop-WithFailure "The current campaign process exited without COMPLETE.marker."
    }
    Start-Sleep -Seconds $PollSeconds
}

# COMPLETE.marker is written immediately before the final progress refresh.
# Allow that final atomic write to settle before validating the phase.
$phase = $null
for ($attempt = 1; $attempt -le 12; $attempt++) {
    if (Test-Path -LiteralPath $progressPath -PathType Leaf) {
        $progress = Get-Content -LiteralPath $progressPath -Raw -Encoding UTF8 |
            ConvertFrom-Json
        $phase = $progress.phase
        if ($phase -eq "complete") {
            break
        }
    }
    Start-Sleep -Seconds $PollSeconds
}
if ($phase -ne "complete") {
    Stop-WithFailure "COMPLETE.marker exists but progress.json did not reach phase 'complete'."
}

if (-not (Test-Path -LiteralPath $pilotProtocolPath -PathType Leaf)) {
    Stop-WithFailure "Prepared pilot protocol is missing: $pilotProtocolPath"
}
$protocol = Get-Content -LiteralPath $pilotProtocolPath -Raw -Encoding UTF8 |
    ConvertFrom-Json
$plans = @($protocol.plans)
if ($plans.Count -ne 23) {
    Stop-WithFailure "Prepared pilot protocol has $($plans.Count) plans instead of 23."
}
if (@($plans | Where-Object { $_.temperatures -ne 8 }).Count -ne 0) {
    Stop-WithFailure "Prepared pilot protocol does not use 8 temperatures for every plan."
}
if (@($plans | Where-Object { $_.qualification_required -ne $false }).Count -ne 0) {
    Stop-WithFailure "Prepared pilot protocol unexpectedly contains a required qualification."
}

if (Test-Path -LiteralPath (Join-Path $outputPath "COMPLETE.marker") -PathType Leaf) {
    Write-ChainLog "Pilot campaign is already complete; no launch required."
    exit 0
}

$escapedOutput = [Regex]::Escape($outputPath)
$existingRunner = Get-CimInstance Win32_Process -ErrorAction SilentlyContinue |
    Where-Object {
        $_.CommandLine -match "run_usgs_tempered_ess_extension\.py" -and
        $_.CommandLine -match $escapedOutput -and
        $_.CommandLine -match "recovery_pilot"
    } |
    Select-Object -First 1
if ($null -ne $existingRunner) {
    Write-ChainLog "Pilot campaign is already running as PID $($existingRunner.ProcessId); no duplicate launch."
    exit 0
}

Write-ChainLog "Current campaign completed; launching the 23 recovery pilots."
$pilotPid = & $launcherPath `
    -Python $Python `
    -Campaign $Campaign `
    -Source $Source `
    -Output $outputPath `
    -Workers $Workers `
    -PlanSet recovery_pilot

@{
    launched_at = (Get-Date).ToString("o")
    pid = [int]$pilotPid
    triggered_by = $completeMarker
    output = $outputPath
    plan_set = "recovery_pilot"
} | ConvertTo-Json | Set-Content -LiteralPath (
    Join-Path $outputPath "CHAIN_LAUNCH.json"
) -Encoding UTF8

Write-ChainLog "Pilot campaign launched as PID $pilotPid."
