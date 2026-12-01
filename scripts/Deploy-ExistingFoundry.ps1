[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [string] $ProjectEndpoint,
    [string] $AgentName = "enterprise-operations-copilot",
    [string] $ModelDeployment = "gpt-5.4-mini",
    [int] $PollSeconds = 10,
    [int] $TimeoutMinutes = 20
)

$ErrorActionPreference = "Stop"
$ProjectEndpoint = $ProjectEndpoint.TrimEnd("/")
$root = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$artifactRoot = Join-Path $root "artifacts"
$staging = Join-Path $artifactRoot "enterprise-deploy-staging"
$zipPath = Join-Path $artifactRoot "$AgentName.zip"
$metadataPath = Join-Path $artifactRoot "$AgentName.metadata.json"
$receiptPath = Join-Path $artifactRoot "$AgentName.deployment.json"

if (-not (Get-Command curl.exe -ErrorAction SilentlyContinue)) {
    throw "curl.exe is required for the Foundry multipart upload."
}

$token = az account get-access-token --resource "https://ai.azure.com" --query accessToken -o tsv
if ($LASTEXITCODE -ne 0 -or [string]::IsNullOrWhiteSpace($token)) {
    throw "Unable to obtain an Azure token for https://ai.azure.com. Run az login."
}
$headers = @{
    Authorization = "Bearer $token"
    Accept = "application/json"
}

New-Item -ItemType Directory -Force -Path $artifactRoot | Out-Null
if (Test-Path $staging) {
    Remove-Item -LiteralPath $staging -Recurse -Force
}
New-Item -ItemType Directory -Force -Path $staging | Out-Null

Copy-Item (Join-Path $root "main.py") $staging
Copy-Item (Join-Path $root "pyproject.toml") $staging
Copy-Item (Join-Path $root "requirements.txt") $staging
Copy-Item (Join-Path $root "src") $staging -Recurse
Copy-Item (Join-Path $root ".agent_configs") $staging -Recurse

if (Test-Path $zipPath) {
    Remove-Item -LiteralPath $zipPath -Force
}
Add-Type -AssemblyName System.IO.Compression.FileSystem
[System.IO.Compression.ZipFile]::CreateFromDirectory($staging, $zipPath)
$sha = (Get-FileHash -LiteralPath $zipPath -Algorithm SHA256).Hash.ToLowerInvariant()

$metadata = [ordered]@{
    description = "Enterprise Agent Optimizer demo with read-only synthetic operations tools."
    definition = [ordered]@{
        kind = "hosted"
        protocol_versions = @(
            [ordered]@{
                protocol = "responses"
                version = "2.0.0"
            }
        )
        cpu = "1"
        memory = "2Gi"
        code_configuration = [ordered]@{
            runtime = "python_3_13"
            entry_point = @("python", "main.py")
            dependency_resolution = "remote_build"
        }
        environment_variables = [ordered]@{
            AZURE_AI_MODEL_DEPLOYMENT_NAME = $ModelDeployment
            MODEL_DEPLOYMENT_NAME = $ModelDeployment
            OPTIMIZATION_LOCAL_DIR = ".agent_configs"
            PYTHONNOUSERSITE = "1"
        }
    }
}
$metadata | ConvertTo-Json -Depth 12 | Set-Content -Path $metadataPath -Encoding utf8

$existing = $false
try {
    $null = Invoke-RestMethod -Method Get `
        -Uri "$ProjectEndpoint/agents/$AgentName`?api-version=v1" `
        -Headers $headers
    $existing = $true
} catch {
    if ($_.Exception.Response.StatusCode.value__ -ne 404) {
        throw
    }
}

$url = if ($existing) {
    "$ProjectEndpoint/agents/$AgentName`?api-version=v1"
} else {
    "$ProjectEndpoint/agents?api-version=v1"
}
$arguments = @(
    "--fail-with-body",
    "-sS",
    "-X", "POST",
    $url,
    "-H", "Authorization: Bearer $token",
    "-H", "Accept: application/json",
    "-H", "x-ms-code-zip-sha256: $sha"
)
if (-not $existing) {
    $arguments += @("-H", "x-ms-agent-name: $AgentName")
}
$arguments += @(
    "-F", "metadata=@$metadataPath;type=application/json",
    "-F", "code=@$zipPath;type=application/zip;filename=$AgentName.zip"
)

$responseText = & curl.exe @arguments
if ($LASTEXITCODE -ne 0) {
    throw "Foundry deployment request failed:`n$responseText"
}
$created = $responseText | ConvertFrom-Json
$version = $created.version
if ([string]::IsNullOrWhiteSpace([string]$version)) {
    $version = $created.versions.latest.version
}
if ([string]::IsNullOrWhiteSpace([string]$version)) {
    throw "Foundry did not return a version:`n$responseText"
}

$deadline = (Get-Date).AddMinutes($TimeoutMinutes)
$status = "creating"
$versionInfo = $null
while ((Get-Date) -lt $deadline) {
    $versionInfo = Invoke-RestMethod -Method Get `
        -Uri "$ProjectEndpoint/agents/$AgentName/versions/$version`?api-version=v1" `
        -Headers $headers
    $status = [string]$versionInfo.status
    Write-Host "Agent $AgentName version $version status: $status"
    if ($status -eq "active") {
        break
    }
    if ($status -eq "failed") {
        throw "Agent provisioning failed:`n$($versionInfo | ConvertTo-Json -Depth 20)"
    }
    Start-Sleep -Seconds $PollSeconds
}
if ($status -ne "active") {
    throw "Timed out after $TimeoutMinutes minutes waiting for agent $AgentName/$version."
}

$invokeUri = "$ProjectEndpoint/agents/$AgentName/endpoint/protocols/openai/responses?api-version=v1"
$invokeBody = @{
    model = $ModelDeployment
    input = "Atlas Packaging has a Home Care disruption in the UK. Give the regional operations lead an evidence-backed, read-only executive brief."
    stream = $false
} | ConvertTo-Json
$invoke = Invoke-RestMethod -Method Post `
    -Uri $invokeUri `
    -Headers ($headers + @{ "Content-Type" = "application/json" }) `
    -Body $invokeBody

$receipt = [ordered]@{
    project_endpoint = $ProjectEndpoint
    agent_name = $AgentName
    version = [string]$version
    model_deployment = $ModelDeployment
    code_sha256 = $sha
    deployed_at_utc = (Get-Date).ToUniversalTime().ToString("o")
    status = $status
    smoke_test_response = $invoke.output_text
}
$receipt | ConvertTo-Json -Depth 20 | Set-Content -Path $receiptPath -Encoding utf8
Write-Host "Deployment receipt: $receiptPath"
Write-Host "Smoke test response:"
Write-Host $invoke.output_text
return $receipt

