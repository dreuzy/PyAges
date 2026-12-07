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
    [int]$Workers = 6
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

$launcher = Join-Path $PSScriptRoot "launch_usgs_tempered_ess_extension.ps1"
& $launcher `
    -Python $Python `
    -Campaign $Campaign `
    -Source $Source `
    -Output $Output `
    -Workers $Workers `
    -PlanSet "priority_a"
