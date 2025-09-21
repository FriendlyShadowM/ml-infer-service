<#
Start the server on a free port, wait until /health is ready, run the Python load tester, then stop the server.
Usage: From project root (PowerShell)
  .\scripts\run_and_test.ps1 --concurrency 50 --duration 30

This script avoids PowerShell execution policy issues if you run it with the Bypass option:
  powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\run_and_test.ps1
#>

param(
    [int]$Concurrency = 50,
    [int]$Duration = 30
)

function Get-FreePort {
    $listener = [System.Net.Sockets.TcpListener]::new([System.Net.IPAddress]::Loopback,0)
    $listener.Start()
    $port = $listener.LocalEndpoint.Port
    $listener.Stop()
    return $port
}

$port = Get-FreePort
Write-Host "Using port $port"

# prefer venv python
$venvPython = Join-Path -Path (Get-Location) -ChildPath ".venv\Scripts\python.exe"
if (Test-Path $venvPython) { $py = $venvPython } elseif (Get-Command python -ErrorAction SilentlyContinue) { $py = 'python' } else { Write-Host 'No python found'; exit 2 }

# start uvicorn as a background job
$startInfo = New-Object System.Diagnostics.ProcessStartInfo
$startInfo.FileName = $py
$startInfo.Arguments = "-m uvicorn app.main:app --host 0.0.0.0 --port $port --workers 1"
$startInfo.RedirectStandardOutput = $true
$startInfo.RedirectStandardError = $true
$startInfo.UseShellExecute = $false
$startInfo.CreateNoWindow = $true

$proc = New-Object System.Diagnostics.Process
$proc.StartInfo = $startInfo
$proc.Start() | Out-Null
Write-Host "Started server PID $($proc.Id). Waiting for readiness..."

# wait for health endpoint
$baseUrl = "http://localhost:$port"
$maxWait = 20
$ready = $false
for ($i=0; $i -lt $maxWait; $i++) {
    try {
        $r = Invoke-RestMethod -Method Get -Uri "$baseUrl/health" -TimeoutSec 2
        if ($r.model_ready -eq $true) { $ready = $true; break }
    } catch { }
    Start-Sleep -Seconds 1
}

if (-not $ready) {
    Write-Host "Server did not become ready. Stopping process..."
    $proc.Kill()
    exit 1
}

Write-Host "Server ready. Running load test..."
& $py .\scripts\load_test.py --url "$baseUrl/predict" --concurrency $Concurrency --duration $Duration

Write-Host "Load test complete. Stopping server PID $($proc.Id)"
try { $proc.Kill() } catch { }

Write-Host "Done."
