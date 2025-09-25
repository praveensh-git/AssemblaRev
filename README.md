# Assembla to Azure DevOps Migration Script

This Python script helps migrate ticket revision data from Assembla to corresponding work items in Azure DevOps (ADO). It retrieves all comments and revisions from an Assembla ticket and posts them as historical comments to the migrated work item in ADO.

## Features

- ✅ Retrieve ticket details and revisions from Assembla API
- ✅ Find corresponding ADO work items by Assembla ticket ID
- ✅ Post revision comments to ADO work items with proper formatting
- ✅ Comprehensive logging and error handling
- ✅ Dry-run mode for testing without making changes
- ✅ Rate limiting to avoid API throttling
- ✅ Configurable settings via INI file

## Prerequisites

1. **Python 3.7+** installed on your system
2. **Assembla API credentials** (API key and secret)
3. **Azure DevOps Personal Access Token** with work item read/write permissions
4. **Migrated work items** must be tagged or have a custom field linking them to original Assembla ticket IDs

## Installation

1. Clone or download this repository
2. Install the required Python packages:

```powershell
pip install -r requirements.txt
```

## Configuration

1. Copy the configuration template:

```powershell
Copy-Item config.ini.template config.ini
```

2. Edit `config.ini` with your actual credentials and settings:

```ini
[assembla]
space_id = your_assembla_space_id
api_key = your_assembla_api_key
api_secret = your_assembla_api_secret

[azure_devops]
organization = your_ado_organization
project = your_ado_project
personal_access_token = your_ado_pat
```

### Getting Assembla API Credentials

1. Log in to your Assembla account
2. Go to **Account Settings** → **API Keys**
3. Generate a new API key and secret
4. Find your Space ID in the URL: `https://app.assembla.com/spaces/{SPACE_ID}`

### Getting Azure DevOps Personal Access Token

1. Go to `https://dev.azure.com/{your_organization}`
2. Click on **User Settings** → **Personal Access Tokens**
3. Create a new token with **Work Items (Read & Write)** permissions

## Usage

### Basic Usage

Migrate revisions for a single Assembla ticket (auto-find linked work item):

```powershell
python assembla_to_ado_migration.py --config config.ini --ticket-id 12345
```

Migrate revisions to a specific ADO work item (bypass search):

```powershell
python assembla_to_ado_migration.py --config config.ini --ticket-id 12345 --ado-work-item-id 67890
```

### Dry Run Mode

Test with a specific ADO work item:

```powershell
python assembla_to_ado_migration.py --config config.ini --ticket-id 12345 --ado-work-item-id 67890 --dry-run
```

### Command Line Options

- `--config`: Path to the configuration file (required)
- `--ticket-id`: Assembla ticket ID to migrate (required)
- `--ado-work-item-id`: Specific ADO work item ID to post revisions to (optional, bypasses search)
- `--dry-run`: Run in test mode without making changes to ADO (optional)

## How It Works

1. **Fetch Assembla Data**: The script connects to Assembla API and retrieves:
   - Ticket details
   - All ticket comments/revisions

2. **Find ADO Work Item**: 
   - **Option A (Automatic)**: Searches for the corresponding ADO work item using:
     - Tags containing `AssemblaID-{ticket_id}`
     - Custom field `Custom.AssemblaTicketId`
   - **Option B (Manual)**: Use a specific work item ID provided via `--ado-work-item-id` parameter

3. **Migrate Revisions**: Posts each Assembla revision as a formatted comment in ADO, including:
   - Original author name
   - Original timestamp
   - Comment content
   - Proper HTML formatting

## 🚀 Quick Start Guide

### For Current Testing (Temporary Work Item)

1. **Install Dependencies:**
   ```powershell
   pip install -r requirements.txt
   ```

2. **Configure Settings:**
   ```powershell
   Copy-Item config.ini.template config.ini
   # Edit config.ini with your actual credentials
   ```

3. **Create a Test Work Item in ADO:**
   - Go to your ADO project
   - Create a new work item (any type: Bug, User Story, etc.)
   - Note the work item ID (e.g., 67890)

4. **Test with Dry Run:**
   ```powershell
   python assembla_to_ado_migration.py --config config.ini --ticket-id 12345 --ado-work-item-id 67890 --dry-run
   ```

5. **Run Actual Migration:**
   ```powershell
   python assembla_to_ado_migration.py --config config.ini --ticket-id 12345 --ado-work-item-id 67890
   ```

### For Future Full Migration

1. **Complete steps 1-2 above**

2. **Set up work item mapping** (choose one):
   - Add tags like `AssemblaID-12345` to migrated work items, OR
   - Create custom field `Custom.AssemblaTicketId` with Assembla ticket IDs

3. **Run without specifying work item ID:**
   ```powershell
   python assembla_to_ado_migration.py --config config.ini --ticket-id 12345
   ```

## Work Item Mapping

The script supports two approaches for linking Assembla tickets to ADO work items:

### Approach 1: Automatic Mapping (Future Migrations)
For fully migrated work items, the script can automatically find the corresponding ADO work item using:

#### Option 1: Tags (Recommended)
Add a tag to each migrated work item: `AssemblaID-{original_ticket_id}`

#### Option 2: Custom Field
Create a custom field called `Custom.AssemblaTicketId` and populate it with the original Assembla ticket ID.

### Approach 2: Manual Mapping (Current/Temporary)
For testing or when you have temporary work items created specifically for migration:

```powershell
# Create a work item in ADO (manually via web interface or API)
# Then specify its ID directly in the command
python assembla_to_ado_migration.py --config config.ini --ticket-id 12345 --ado-work-item-id 67890
```

**Benefits of Manual Mapping:**
- ✅ Perfect for testing before full migration
- ✅ Allows migration of specific tickets to temporary work items
- ✅ No need to set up tags or custom fields initially
- ✅ Immediate testing and validation

## Logging

The script creates detailed logs in:
- **Console output**: Real-time progress and status
- **migration.log**: Detailed log file with all operations

Log levels include:
- INFO: General progress information
- WARNING: Non-critical issues
- ERROR: Failed operations
- DEBUG: Detailed debugging information

## Error Handling

The script handles various error scenarios:
- Invalid API credentials
- Network connectivity issues
- Rate limiting from APIs
- Missing work items in ADO
- Malformed revision data

## Rate Limiting

The script includes built-in rate limiting:
- 0.5 second delay between API calls (configurable)
- Retry logic for failed requests
- Respect for API rate limits

## Batch Processing

For processing multiple tickets, you can create a batch script:

```powershell
# batch_migrate.ps1
$tickets = @("12345", "12346", "12347")

foreach ($ticket in $tickets) {
    Write-Host "Processing ticket $ticket"
    python assembla_to_ado_migration.py --config config.ini --ticket-id $ticket
    Start-Sleep -Seconds 2
}
```

## Security Considerations

- Store configuration files securely
- Use environment variables for sensitive data in production
- Regularly rotate API tokens
- Limit Personal Access Token permissions to minimum required

## Troubleshooting

### Common Issues

1. **"No ADO work item found"**
   - Verify the work item has proper tags or custom field
   - Check the ticket ID is correct
   - Ensure you have access to the ADO project

2. **Authentication errors**
   - Verify API credentials are correct
   - Check Personal Access Token permissions
   - Ensure tokens haven't expired

3. **Rate limiting errors**
   - Increase delay in configuration
   - Run smaller batches
   - Check API quota limits

### Debug Mode

For detailed debugging, modify the logging level in the script:

```python
logging.basicConfig(level=logging.DEBUG)
```

## Example Output

```
2025-09-25 10:15:30 - INFO - Starting migration for Assembla ticket 12345
2025-09-25 10:15:31 - INFO - Retrieved 5 revisions for ticket 12345
2025-09-25 10:15:32 - INFO - Found ADO work item 67890 for Assembla ticket 12345
2025-09-25 10:15:33 - INFO - Migrating revision 1/5
2025-09-25 10:15:34 - INFO - Successfully added revision comment to work item 67890
2025-09-25 10:15:35 - INFO - Migration completed: 5/5 revisions migrated successfully
```

## API Documentation

- [Assembla API Documentation](https://api-doc.assembla.com/)
- [Azure DevOps REST API Documentation](https://docs.microsoft.com/en-us/rest/api/azure/devops/)

## License

This script is provided as-is for migration purposes. Please ensure compliance with both Assembla and Azure DevOps API terms of service.

## Support

For issues or questions:
1. Check the troubleshooting section above
2. Review the log files for detailed error information
3. Verify API credentials and permissions
4. Test with a single ticket using dry-run mode first