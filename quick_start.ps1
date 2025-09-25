# Quick start PowerShell script for your specific Assembla to ADO migration
# Your data: Assembla ticket 197 (CP-61) -> ADO work item 247

Write-Host "====================================================" -ForegroundColor Green
Write-Host "Assembla to ADO Migration - Quick Start" -ForegroundColor Green
Write-Host "====================================================" -ForegroundColor Green
Write-Host "Your specific migration:" -ForegroundColor Yellow
Write-Host "- Assembla Ticket: 197 (CP-61)" -ForegroundColor Yellow
Write-Host "- ADO Work Item: 247" -ForegroundColor Yellow
Write-Host "====================================================" -ForegroundColor Green
Write-Host ""

# Check if Python is installed
try {
    $pythonVersion = python --version 2>&1
    Write-Host "✓ Python is installed: $pythonVersion" -ForegroundColor Green
}
catch {
    Write-Host "❌ ERROR: Python is not installed or not in PATH" -ForegroundColor Red
    Write-Host "Please install Python 3.7+ and try again" -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}

# Check if config file exists
if (-not (Test-Path "config_your_data.ini")) {
    Write-Host ""
    Write-Host "❌ Configuration file not found!" -ForegroundColor Red
    Write-Host ""
    Write-Host "Please:" -ForegroundColor Yellow
    Write-Host "1. Edit config_your_data.ini" -ForegroundColor Yellow
    Write-Host "2. Add your Assembla API credentials" -ForegroundColor Yellow
    Write-Host "3. Add your Azure DevOps Personal Access Token" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "Then run this script again." -ForegroundColor Yellow
    Read-Host "Press Enter to exit"
    exit 1
}

Write-Host "✓ Configuration file found" -ForegroundColor Green

# Install dependencies
Write-Host ""
Write-Host "Installing Python dependencies..." -ForegroundColor Cyan
try {
    pip install -r requirements.txt
    if ($LASTEXITCODE -ne 0) { 
        throw "pip install failed" 
    }
    Write-Host "✓ Dependencies installed" -ForegroundColor Green
}
catch {
    Write-Host "❌ ERROR: Failed to install dependencies" -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}

# Run dry run first
Write-Host ""
Write-Host "====================================================" -ForegroundColor Green
Write-Host "Running DRY RUN (no changes will be made)" -ForegroundColor Green
Write-Host "====================================================" -ForegroundColor Green

try {
    python assembla_to_ado_migration.py --config config_your_data.ini --ticket-id 197 --ado-work-item-id 247 --dry-run
    if ($LASTEXITCODE -ne 0) { 
        throw "Dry run failed" 
    }
}
catch {
    Write-Host ""
    Write-Host "❌ Dry run failed! Please check your configuration." -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}

Write-Host ""
Write-Host "====================================================" -ForegroundColor Green
Write-Host "Dry run completed successfully!" -ForegroundColor Green
Write-Host "====================================================" -ForegroundColor Green
Write-Host ""

# Ask user if they want to proceed
$proceed = Read-Host "Do you want to proceed with the actual migration? (y/N)"
if ($proceed -ne "y" -and $proceed -ne "Y") {
    Write-Host "Migration cancelled by user." -ForegroundColor Yellow
    Read-Host "Press Enter to exit"
    exit 0
}

# Run actual migration
Write-Host ""
Write-Host "====================================================" -ForegroundColor Green
Write-Host "Running ACTUAL MIGRATION" -ForegroundColor Green
Write-Host "====================================================" -ForegroundColor Green

try {
    python assembla_to_ado_migration.py --config config_your_data.ini --ticket-id 197 --ado-work-item-id 247
    if ($LASTEXITCODE -ne 0) { 
        throw "Migration failed" 
    }
}
catch {
    Write-Host ""
    Write-Host "❌ Migration failed! Check the logs for details." -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}

Write-Host ""
Write-Host "====================================================" -ForegroundColor Green
Write-Host "✅ Migration completed successfully!" -ForegroundColor Green
Write-Host "====================================================" -ForegroundColor Green
Write-Host ""
Write-Host "Check your ADO work item at:" -ForegroundColor Cyan
Write-Host "https://dev.azure.com/praveenhuliyappanavar/Assembla-ado/_workitems/edit/247" -ForegroundColor Blue
Write-Host ""
Write-Host "Check migration.log for detailed information." -ForegroundColor Gray
Write-Host ""
Read-Host "Press Enter to exit"