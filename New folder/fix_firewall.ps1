# Run this script as Administrator to allow Python through Windows Firewall
# Right-click PowerShell -> Run as Administrator, then run this script

# Get Python executable path
$pythonPath = (Get-Command python).Source

Write-Host "Adding firewall rule for Python: $pythonPath" -ForegroundColor Yellow

# Add inbound rule
New-NetFirewallRule -DisplayName "Python Neo4j Inbound" `
    -Direction Inbound `
    -Program $pythonPath `
    -Action Allow `
    -Protocol TCP `
    -LocalPort 7687

# Add outbound rule
New-NetFirewallRule -DisplayName "Python Neo4j Outbound" `
    -Direction Outbound `
    -Program $pythonPath `
    -Action Allow `
    -Protocol TCP `
    -RemotePort 7687

Write-Host "✅ Firewall rules added successfully!" -ForegroundColor Green
Write-Host "Try running 'python quick_test.py' again" -ForegroundColor Cyan
