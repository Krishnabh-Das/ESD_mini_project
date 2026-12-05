param(
    [string]$AdminEmails = ""
)

$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

$envFile = Join-Path $PSScriptRoot ".env"
if (Test-Path $envFile) {
    Get-Content $envFile | ForEach-Object {
        $line = $_.Trim()
        if (-not $line -or $line.StartsWith("#")) { return }
        $parts = $line -split "=", 2
        if ($parts.Length -eq 2) {
            $name = $parts[0].Trim()
            $value = $parts[1].Trim().Trim('"')
            Set-Item -Path "Env:$name" -Value $value
        }
    }
    Write-Host "Loaded backend/.env"
} else {
    Write-Host "No backend/.env found. Copy .env.example to .env and fill Google OAuth values."
}

if ($AdminEmails) {
    $env:ADMIN_EMAILS = $AdminEmails
}

if (-not $env:GOOGLE_CLIENT_ID -or $env:GOOGLE_CLIENT_ID -like "your-google*") {
    Write-Host "WARNING: GOOGLE_CLIENT_ID is not set. OAuth login will fail until .env is configured."
}

Write-Host "Starting Academic ERP backend on http://localhost:8080 ..."
.\mvnw.cmd spring-boot:run
