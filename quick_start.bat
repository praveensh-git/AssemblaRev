@echo off
REM Quick start script for your specific Assembla to ADO migration
REM Your data: Assembla ticket 197 (CP-61) -> ADO work item 247

echo ====================================================
echo Assembla to ADO Migration - Quick Start
echo ====================================================
echo Your specific migration:
echo - Assembla Ticket: 197 (CP-61)  
echo - ADO Work Item: 247
echo ====================================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.7+ and try again
    pause
    exit /b 1
)

echo ✓ Python is installed

REM Check if config file exists
if not exist "config_your_data.ini" (
    echo.
    echo ❌ Configuration file not found!
    echo.
    echo Please:
    echo 1. Edit config_your_data.ini
    echo 2. Add your Assembla API credentials
    echo 3. Add your Azure DevOps Personal Access Token
    echo.
    echo Then run this script again.
    pause
    exit /b 1
)

echo ✓ Configuration file found

REM Install dependencies
echo.
echo Installing Python dependencies...
pip install -r requirements.txt
if errorlevel 1 (
    echo ERROR: Failed to install dependencies
    pause
    exit /b 1
)

echo ✓ Dependencies installed

REM Run dry run first
echo.
echo ====================================================
echo Running DRY RUN (no changes will be made)
echo ====================================================
python assembla_to_ado_migration.py --config config_your_data.ini --ticket-id 197 --ado-work-item-id 247 --dry-run

if errorlevel 1 (
    echo.
    echo ❌ Dry run failed! Please check your configuration.
    pause
    exit /b 1
)

echo.
echo ====================================================
echo Dry run completed successfully!
echo ====================================================
echo.

REM Ask user if they want to proceed
set /p proceed="Do you want to proceed with the actual migration? (y/N): "
if /i not "%proceed%"=="y" (
    echo Migration cancelled by user.
    pause
    exit /b 0
)

REM Run actual migration
echo.
echo ====================================================
echo Running ACTUAL MIGRATION
echo ====================================================
python assembla_to_ado_migration.py --config config_your_data.ini --ticket-id 197 --ado-work-item-id 247

if errorlevel 1 (
    echo.
    echo ❌ Migration failed! Check the logs for details.
    pause
    exit /b 1
)

echo.
echo ====================================================
echo ✅ Migration completed successfully!
echo ====================================================
echo.
echo Check your ADO work item at:
echo https://dev.azure.com/praveenhuliyappanavar/Assembla-ado/_workitems/edit/247
echo.
echo Check migration.log for detailed information.
echo.
pause