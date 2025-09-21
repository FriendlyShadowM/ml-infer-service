<#
Simple PowerShell smoke-test for the ML inference service.
Usage: from project root (PowerShell)
  .\scripts\test.ps1

If running the script is blocked by ExecutionPolicy, either run the commands interactively
or use Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned -Force first.
#>

Param(
    [string]$BaseUrl = 'http://localhost:8000'
)

Write-Host "Checking health at $BaseUrl/health..."
try {
    $h = Invoke-RestMethod -Method Get -Uri "$BaseUrl/health"
    Write-Host "Health response:`n" ($h | ConvertTo-Json -Depth 5)
} catch {
    Write-Host "Health check failed:`n$_"
    exit 1
}

Write-Host "Sending predict request..."
$payload = @{ features = @(0.1,0.0,0.2,0.3,0.9,0.5,0.1,0.7,0.2,0.4,0.6,0.8,0.0,0.1,0.3,0.2) } | ConvertTo-Json

try {
    $resp = Invoke-WebRequest -Method Post -Uri "$BaseUrl/predict" -Body $payload -ContentType 'application/json'
    Write-Host "Server-Timing: " $resp.Headers['Server-Timing']
    $body = $resp.Content | ConvertFrom-Json
    Write-Host "Predict response:`n" ($body | ConvertTo-Json -Depth 5)
} catch {
    Write-Host "Predict request failed:`n$_"
    exit 1
}

Write-Host "Done."
