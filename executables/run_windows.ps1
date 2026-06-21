$ErrorActionPreference = "Stop"

if (-not (Get-Command py -ErrorAction SilentlyContinue)) {
    Write-Host 'Python launcher "py" was not found.'
    Write-Host "Install Python 3 from python.org, then try again."
    exit 1
}

py -3 -m luccio_carlo_restaurant
