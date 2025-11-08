# Start Streamlit Dashboard
Write-Host "Starting Real-Time Stock Market Dashboard..." -ForegroundColor Green
Set-Location $PSScriptRoot

# Start Streamlit in the background
$job = Start-Job -ScriptBlock {
    Set-Location $using:PSScriptRoot
    python -m streamlit run app.py --server.port 8501
}

# Wait for server to start
Write-Host "Waiting for server to start..." -ForegroundColor Yellow
Start-Sleep -Seconds 5

# Check if server is running
$maxAttempts = 10
$attempt = 0
$serverReady = $false

while ($attempt -lt $maxAttempts -and -not $serverReady) {
    $connection = Test-NetConnection -ComputerName localhost -Port 8501 -WarningAction SilentlyContinue -InformationLevel Quiet
    if ($connection) {
        $serverReady = $true
        Write-Host "Server is ready!" -ForegroundColor Green
    } else {
        $attempt++
        Write-Host "Waiting... ($attempt/$maxAttempts)" -ForegroundColor Yellow
        Start-Sleep -Seconds 2
    }
}

if ($serverReady) {
    Write-Host "Opening browser..." -ForegroundColor Green
    Start-Process "http://localhost:8501"
    Write-Host "Dashboard is running! Press Ctrl+C to stop." -ForegroundColor Green
    # Wait for job
    Receive-Job -Job $job -Wait
} else {
    Write-Host "Server failed to start. Check the output above for errors." -ForegroundColor Red
    Stop-Job -Job $job
    Remove-Job -Job $job
}

