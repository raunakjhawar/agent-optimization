[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [string] $ProjectEndpoint,
    [Parameter(Mandatory = $true)]
    [string] $AgentName,
    [Parameter(Mandatory = $true)]
    [string] $BaselineModel,
    [Parameter(Mandatory = $true)]
    [string] $EvalModel,
    [Parameter(Mandatory = $true)]
    [string] $OptimizationModel,
    [string[]] $ModelSearchSpace = @(),
    [ValidateRange(2, 10)]
    [int] $MaxCandidates = 2,
    [switch] $Submit
)

$ErrorActionPreference = "Stop"

if (-not (Get-Command azd -ErrorAction SilentlyContinue)) {
    throw "Azure Developer CLI (azd) is required."
}

$requestPath = & .\scripts\New-OptimizationRequest.ps1 `
    -AgentName $AgentName `
    -BaselineModel $BaselineModel `
    -EvalModel $EvalModel `
    -OptimizationModel $OptimizationModel `
    -ModelSearchSpace $ModelSearchSpace `
    -MaxCandidates $MaxCandidates

azd ai project set $ProjectEndpoint
azd ai project show

$command = @(
    "azd", "ai", "agent", "optimize",
    "--project-endpoint", "`"$ProjectEndpoint`"",
    "--agent", "`"$AgentName`"",
    "--config", "`"$requestPath`""
)
Write-Host ""
Write-Host "Existing-project optimization command (no azd provision):"
Write-Host ($command -join " ")
if (-not $Submit) {
    Write-Host ""
    Write-Host "Dry run only. Review the request, then rerun with -Submit."
    return
}

$metadataPath = ".\.agent_configs\baseline\metadata.yaml"
$metadata = Get-Content -Path $metadataPath -Raw
$metadata = $metadata -replace '(?m)^model:\s*.+$', ("model: " + $BaselineModel)
Set-Content -Path $metadataPath -Value $metadata -Encoding utf8

azd ai agent optimize `
    --project-endpoint $ProjectEndpoint `
    --agent $AgentName `
    --config $requestPath

