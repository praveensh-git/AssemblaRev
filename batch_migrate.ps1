# PowerShell batch migration script
# Alternative to the Python batch script for Windows users

param(
    [Parameter(Mandatory=$true)]
    [string]$ConfigFile,
    
    [Parameter(Mandatory=$true)]
    [string[]]$TicketIds,
    
    [int]$AdoWorkItemId,
    
    [switch]$DryRun,
    
    [int]$DelaySeconds = 2
)

Write-Host "Starting batch migration for $($TicketIds.Count) tickets..." -ForegroundColor Green

$successful = 0
$failed = 0

for ($i = 0; $i -lt $TicketIds.Count; $i++) {
    $ticketId = $TicketIds[$i]
    $progress = $i + 1
    
    Write-Host "[$progress/$($TicketIds.Count)] Processing ticket: $ticketId" -ForegroundColor Yellow
    
    try {
        $arguments = @(
            "assembla_to_ado_migration.py"
            "--config", $ConfigFile
            "--ticket-id", $ticketId
        )
        
        if ($AdoWorkItemId) {
            $arguments += "--ado-work-item-id", $AdoWorkItemId
        }
        
        if ($DryRun) {
            $arguments += "--dry-run"
        }
        
        $result = & python $arguments
        
        if ($LASTEXITCODE -eq 0) {
            $successful++
            Write-Host "✓ Successfully processed ticket $ticketId" -ForegroundColor Green
        } else {
            $failed++
            Write-Host "✗ Failed to process ticket $ticketId" -ForegroundColor Red
        }
    }
    catch {
        $failed++
        Write-Host "✗ Error processing ticket $ticketId : $($_.Exception.Message)" -ForegroundColor Red
    }
    
    # Add delay between tickets (except for the last one)
    if ($i -lt $TicketIds.Count - 1) {
        Write-Host "Waiting $DelaySeconds seconds before next ticket..." -ForegroundColor Gray
        Start-Sleep -Seconds $DelaySeconds
    }
}

Write-Host "`nBatch migration completed!" -ForegroundColor Green
Write-Host "Successful: $successful" -ForegroundColor Green
Write-Host "Failed: $failed" -ForegroundColor Red
Write-Host "Total: $($TicketIds.Count)" -ForegroundColor Blue

if ($failed -gt 0) {
    Write-Host "Some tickets failed to migrate. Check the logs for details." -ForegroundColor Yellow
    exit 1
} else {
    Write-Host "All tickets migrated successfully!" -ForegroundColor Green
    exit 0
}

<#
.SYNOPSIS
    Batch migration script for Assembla to Azure DevOps

.DESCRIPTION
    This PowerShell script processes multiple Assembla tickets and migrates their revisions to Azure DevOps work items.

.PARAMETER ConfigFile
    Path to the configuration file

.PARAMETER TicketIds
    Array of Assembla ticket IDs to migrate

.PARAMETER AdoWorkItemId
    Specific ADO work item ID to post ALL ticket revisions to (optional)

.PARAMETER DryRun
    Run in test mode without making changes to ADO

.PARAMETER DelaySeconds
    Delay between processing tickets (default: 2 seconds)

.EXAMPLE
    .\batch_migrate.ps1 -ConfigFile config.ini -TicketIds @("12345", "12346", "12347")

.EXAMPLE
    .\batch_migrate.ps1 -ConfigFile config.ini -TicketIds @("12345", "12346") -AdoWorkItemId 67890

.EXAMPLE
    .\batch_migrate.ps1 -ConfigFile config.ini -TicketIds @("12345", "12346") -DryRun

.EXAMPLE
    # Process tickets from a file
    $tickets = Get-Content "tickets.txt" | Where-Object { $_ -notmatch "^#" -and $_.Trim() -ne "" }
    .\batch_migrate.ps1 -ConfigFile config.ini -TicketIds $tickets
#>