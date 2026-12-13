# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [string]$Python,

    [Parameter(Mandatory = $true)]
    [string]$Source,

    [string]$Audit,

    [Parameter(Mandatory = $true)]
    [string]$RecentMh,

    [Parameter(Mandatory = $true)]
    [string]$Output,

    [ValidateRange(6, 9)]
    [int]$Workers = 8,

    [ValidateRange(1, 10)]
    [int]$StageRetries = 3,

    [switch]$RunStandard,

    [switch]$PlanOnly
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

function Resolve-RequiredPath {
    param(
        [Parameter(Mandatory = $true)]
        [string]$Path,

        [Parameter(Mandatory = $true)]
        [string]$Description,

        [switch]$Leaf
    )

    $resolved = Resolve-Path -LiteralPath $Path -ErrorAction Stop
    if ($Leaf -and -not (Test-Path -LiteralPath $resolved.Path -PathType Leaf)) {
        throw "$Description must be a file: $Path"
    }
    if (-not $Leaf -and -not (Test-Path -LiteralPath $resolved.Path -PathType Container)) {
        throw "$Description must be a directory: $Path"
    }
    return $resolved.Path
}

function Format-NativeArgument {
    param([Parameter(Mandatory = $true)][string]$Value)

    return '"' + $Value.Replace('"', '\"') + '"'
}

$pythonPath = Resolve-RequiredPath -Path $Python -Description "Python executable" -Leaf
$sourcePath = Resolve-RequiredPath -Path $Source -Description "prepared USGS source"
$recentMhPath = Resolve-RequiredPath -Path $RecentMh -Description "recent MH summary" -Leaf
if ($RunStandard -and -not [string]::IsNullOrWhiteSpace($Audit)) {
    throw "Audit and RunStandard are mutually exclusive"
}
if ($RunStandard -and $PlanOnly) {
    throw "PlanOnly requires an existing Audit"
}
if (-not $RunStandard -and [string]::IsNullOrWhiteSpace($Audit)) {
    throw "Audit is required unless RunStandard is enabled"
}
if (-not $RunStandard) {
    $auditPath = Resolve-RequiredPath -Path $Audit -Description "USGS audit" -Leaf
}
$repositoryRoot = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot "..\..")).Path
$outputPath = [System.IO.Path]::GetFullPath($Output)
$logDirectory = Join-Path $outputPath "logs"
$stdoutPath = Join-Path $logDirectory "orchestrator.stdout.log"
$stderrPath = Join-Path $logDirectory "orchestrator.stderr.log"

New-Item -ItemType Directory -Force -Path $logDirectory | Out-Null
$arguments = @(
    "-m", "scripts.qualification.run_usgs_qualified_campaign",
    "--source", (Format-NativeArgument $sourcePath),
    "--recent-mh", (Format-NativeArgument $recentMhPath),
    "--output", (Format-NativeArgument $outputPath),
    "--workers", $Workers.ToString(),
    "--stage-retries", $StageRetries.ToString()
)
if ($RunStandard) {
    $arguments += "--run-standard"
}
else {
    $arguments += @("--audit", (Format-NativeArgument $auditPath))
}
if ($PlanOnly) {
    $arguments += "--plan-only"
}

$process = Start-Process `
    -FilePath $pythonPath `
    -ArgumentList $arguments `
    -WorkingDirectory $repositoryRoot `
    -RedirectStandardOutput $stdoutPath `
    -RedirectStandardError $stderrPath `
    -WindowStyle Hidden `
    -PassThru

@{
    launched_at = (Get-Date).ToString("o")
    pid = $process.Id
    output = $outputPath
    workers = $Workers
    stage_retries = $StageRetries
    run_standard = [bool]$RunStandard
    plan_only = [bool]$PlanOnly
    stdout = $stdoutPath
    stderr = $stderrPath
} | ConvertTo-Json | Set-Content -LiteralPath (
    Join-Path $outputPath "launcher.json"
) -Encoding UTF8

Write-Output $process.Id
