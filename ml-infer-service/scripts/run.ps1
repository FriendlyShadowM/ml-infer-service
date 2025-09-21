<#
Helper runner: if Docker is available, build and run the container; otherwise run the app directly using the project's venv (if present) or system python.
Usage:
  .\scripts\run.ps1        # default behavior
  .\scripts\run.ps1 -SkipBuild  # skip docker build when running container
#>

param(
    [switch]$SkipBuild = $false,
    [int]$Port = 8000
)

function Has-Command($name) {
    return (Get-Command $name -ErrorAction SilentlyContinue) -ne $null
}

if (Has-Command 'docker') {
    Write-Host "Docker detected. Building and running container..."
    if (-not $SkipBuild) {
        docker build -t ml-infer-service:latest .
    }
    docker run --rm -p $Port:8000 ml-infer-service:latest
    exit $LASTEXITCODE
}

Write-Host "Docker not found. Falling back to running uvicorn with the venv or system python."

# prefer the venv python if it exists
$venvPython = Join-Path -Path (Get-Location) -ChildPath ".venv\Scripts\python.exe"
if (Test-Path $venvPython) {
    Write-Host "Using venv python: $venvPython"
    & $venvPython -m uvicorn app.main:app --host 0.0.0.0 --port $Port --workers 1
    exit $LASTEXITCODE
}

# otherwise use system python
if (Has-Command 'python') {
    Write-Host "Using system python"
    python -m uvicorn app.main:app --host 0.0.0.0 --port $Port --workers 1
    exit $LASTEXITCODE
}

Write-Host "No python or docker executable found in PATH. Install Python or Docker and try again."
exit 2
