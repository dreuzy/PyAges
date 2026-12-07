# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

$ErrorActionPreference = "Stop"

$python = "C:\pyages-runs\_venv_pypesto_0_8_0\Scripts\python.exe"
$script = "C:\codes\pyages\scripts\qualification\run_usgs_tempered_ess_extension.py"
$campaign = "C:\pyages-runs\usgs_tempered_full_233_20261207T004743"
$source = "C:\pyages-runs\_usgs_portability_prepare_smoke_20261203"
$output = "C:\pyages-runs\usgs_tempered_ess_extension_20261207"
$stdout = Join-Path $output "logs\campaign.stdout.log"
$stderr = Join-Path $output "logs\campaign.stderr.log"

New-Item -ItemType Directory -Force -Path (Split-Path $stdout) | Out-Null
$arguments = @(
    $script,
    "--campaign", $campaign,
    "--source", $source,
    "--output", $output,
    "--workers", "8"
)
$process = Start-Process `
    -FilePath $python `
    -ArgumentList $arguments `
    -WorkingDirectory "C:\codes\pyages" `
    -RedirectStandardOutput $stdout `
    -RedirectStandardError $stderr `
    -WindowStyle Hidden `
    -PassThru

@{
    launched_at = (Get-Date).ToString("o")
    pid = $process.Id
    output = $output
    stdout = $stdout
    stderr = $stderr
} | ConvertTo-Json | Set-Content -Encoding UTF8 (Join-Path $output "launcher.json")

Write-Output $process.Id
