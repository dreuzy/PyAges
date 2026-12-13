# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

[CmdletBinding()]
param(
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

    [ValidateSet(
        "ess_extension",
        "priority_a",
        "recovery_accessible",
        "recovery_hard",
        "recovery_likely",
        "recovery_pilot",
        "recovery_promoted"
    )]
    [string]$PlanSet = "ess_extension",

    [string[]]$SkipQualifiedFrom = @(),

    [switch]$PrepareOnly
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
$campaignPath = Resolve-RequiredPath -Path $Campaign -Description "source campaign"
$sourcePath = Resolve-RequiredPath -Path $Source -Description "prepared USGS source"
$qualifiedRoots = @(
    foreach ($root in $SkipQualifiedFrom) {
        Resolve-RequiredPath -Path $root -Description "qualified-result root"
    }
)
$repositoryRoot = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot "..\..")).Path
$runnerPath = Join-Path $PSScriptRoot "run_usgs_tempered_ess_extension.py"
$outputPath = [System.IO.Path]::GetFullPath($Output)
$logDirectory = Join-Path $outputPath "logs"
$stdoutPath = Join-Path $logDirectory "campaign.stdout.log"
$stderrPath = Join-Path $logDirectory "campaign.stderr.log"

if (-not (Test-Path -LiteralPath $runnerPath -PathType Leaf)) {
    throw "Tempered ESS runner not found: $runnerPath"
}

New-Item -ItemType Directory -Force -Path $logDirectory | Out-Null
$arguments = @(
    (Format-NativeArgument $runnerPath),
    "--campaign", (Format-NativeArgument $campaignPath),
    "--source", (Format-NativeArgument $sourcePath),
    "--output", (Format-NativeArgument $outputPath),
    "--workers", $Workers.ToString(),
    "--plan-set", $PlanSet
)
foreach ($root in $qualifiedRoots) {
    $arguments += "--skip-qualified-from"
    $arguments += (Format-NativeArgument $root)
}
if ($PrepareOnly) {
    $arguments += "--prepare-only"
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
    plan_set = $PlanSet
    skip_qualified_from = $qualifiedRoots
    stdout = $stdoutPath
    stderr = $stderrPath
} | ConvertTo-Json | Set-Content -LiteralPath (Join-Path $outputPath "launcher.json") -Encoding UTF8

Write-Output $process.Id
