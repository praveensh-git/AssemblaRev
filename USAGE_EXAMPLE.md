# Quick Usage Example for Current Scenario

This file shows how to use the migration script with a temporary ADO work item.

## Step 1: Setup

1. Copy and configure the settings:
```powershell
Copy-Item config.ini.template config.ini
# Edit config.ini with your Assembla and ADO credentials
```

2. Install dependencies:
```powershell
pip install -r requirements.txt
```

## Step 2: Create Temporary Work Item

1. Go to your Azure DevOps project
2. Create a new work item (any type - Bug, Task, User Story, etc.)
3. Give it a title like "Test Migration - Assembla Ticket 12345"
4. Note the work item ID from the URL (e.g., https://dev.azure.com/yourorg/yourproject/_workitems/edit/67890)

## Step 3: Test Migration (Dry Run)

```powershell
# Replace 12345 with your actual Assembla ticket ID
# Replace 67890 with your actual ADO work item ID
python assembla_to_ado_migration.py --config config.ini --ticket-id 12345 --ado-work-item-id 67890 --dry-run
```

This will:
- ✅ Connect to Assembla and fetch the ticket revisions
- ✅ Verify the ADO work item exists
- ✅ Show what would be migrated (without actually doing it)
- ✅ Display all revision details in the console

## Step 4: Actual Migration

If the dry run looks good:

```powershell
python assembla_to_ado_migration.py --config config.ini --ticket-id 12345 --ado-work-item-id 67890
```

This will:
- ✅ Fetch all revisions from Assembla ticket 12345
- ✅ Post them as formatted comments to ADO work item 67890
- ✅ Preserve original author names and timestamps
- ✅ Create detailed logs

## Step 5: Verify Results

1. Go to your ADO work item: https://dev.azure.com/yourorg/yourproject/_workitems/edit/67890
2. Check the "History" tab to see the migrated comments
3. Each comment will show:
   - "Migrated from Assembla" header
   - Original author name
   - Original date/time
   - Original comment content

## Batch Processing Multiple Tickets

If you have multiple Assembla tickets to test:

1. Create a tickets.txt file:
```
12345
12346
12347
```

2. Run batch migration to the same work item:
```powershell
python batch_migrate.py --config config.ini --ticket-list tickets.txt --ado-work-item-id 67890 --dry-run
```

Or using PowerShell:
```powershell
.\batch_migrate.ps1 -ConfigFile config.ini -TicketIds @("12345", "12346", "12347") -AdoWorkItemId 67890 -DryRun
```

## Sample Output

```
2025-09-25 10:15:30 - INFO - Starting migration for Assembla ticket 12345
2025-09-25 10:15:31 - INFO - Using specified ADO work item ID: 67890
2025-09-25 10:15:32 - INFO - Verified work item 67890: 'Test Migration - Assembla Ticket 12345'
2025-09-25 10:15:33 - INFO - Retrieved 3 revisions for ticket 12345
2025-09-25 10:15:34 - INFO - Migrating revision 1/3
2025-09-25 10:15:35 - INFO - Successfully added revision comment to work item 67890
2025-09-25 10:15:36 - INFO - Migration completed: 3/3 revisions migrated successfully
```

## Tips

- Always start with `--dry-run` to test
- You can use the same ADO work item for testing multiple Assembla tickets
- Check the migration.log file for detailed information
- The script automatically formats comments with HTML for better readability in ADO