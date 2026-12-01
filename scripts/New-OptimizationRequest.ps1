[CmdletBinding()]
param(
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
    [string] $OutputPath = ".\artifacts\optimization-request.json"
)

$options = [ordered]@{
    eval_model = $EvalModel
    optimization_model = $OptimizationModel
    max_candidates = $MaxCandidates
}
if ($ModelSearchSpace.Count -gt 0) {
    $options.optimization_config = [ordered]@{
        model_search_space = $ModelSearchSpace
    }
}

$request = [ordered]@{
    name = "enterprise-optimizer"
    agent = [ordered]@{
        name = $AgentName
        kind = "hosted"
        model = $BaselineModel
        config = ".agent_configs/baseline/metadata.yaml"
    }
    dataset = [ordered]@{
        local_uri = "./evals/enterprise-golden.jsonl"
    }
    evaluators = @("builtin.task_adherence")
    options = $options
}

$resolvedOutput = Join-Path (Get-Location) $OutputPath
$outputDirectory = Split-Path -Parent $resolvedOutput
New-Item -ItemType Directory -Force -Path $outputDirectory | Out-Null
$request | ConvertTo-Json -Depth 12 | Set-Content -Path $resolvedOutput -Encoding utf8
Write-Host "Wrote optimization request: $resolvedOutput"
return $resolvedOutput

