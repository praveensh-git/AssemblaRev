#!/usr/bin/env python3
"""
Assembla to Azure DevOps Migration Script

This script retrieves ticket revision data from Assembla and posts it to 
corresponding migrated work items in Azure DevOps.

Requirements:
- requests library for HTTP API calls
- python-dotenv for environment variable management
- configparser for configuration file handling

Usage:
    python assembla_to_ado_migration.py --config config.ini --ticket-id 12345
"""

import requests
import json
import logging
import argparse
import configparser
import os
from datetime import datetime
from typing import Dict, List, Optional, Any
from urllib.parse import urljoin
import time

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('migration.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class AssemblaAPI:
    """Handler for Assembla API operations"""
    
    def __init__(self, space_id: str, api_key: str, api_secret: str, base_url: str = "https://api.assembla.com"):
        self.space_id = space_id
        self.api_key = api_key
        self.api_secret = api_secret
        self.base_url = base_url
        self.session = requests.Session()
        # Use header authentication instead of Basic Auth
        self.session.headers.update({
            'x-api-key': api_key,
            'x-api-secret': api_secret,
            'Content-Type': 'application/json',
            'Accept': 'application/json'
        })
    
    def test_connection(self) -> bool:
        """
        Test the connection to Assembla API
        
        Returns:
            True if connection successful, False otherwise
        """
        try:
            # Test with a simple spaces endpoint
            url = f"{self.base_url}/v1/spaces/{self.space_id}.json"
            logger.info(f"Testing connection to: {url}")
            
            response = self.session.get(url)
            
            if response.status_code == 401:
                logger.error("❌ Authentication failed (401 Unauthorized)")
                logger.error("Please check your API key and secret")
                return False
            elif response.status_code == 403:
                logger.error("❌ Access forbidden (403 Forbidden)")
                logger.error("API key doesn't have permission to access this space")
                return False
            elif response.status_code == 404:
                logger.error("❌ Space not found (404 Not Found)")
                logger.error("Please check your space ID")
                return False
            
            response.raise_for_status()
            space_data = response.json()
            logger.info(f"✅ Connection successful! Space: {space_data.get('name', 'Unknown')}")
            return True
            
        except requests.exceptions.RequestException as e:
            logger.error(f"❌ Connection test failed: {e}")
            return False
    
    def get_ticket_revisions(self, ticket_id: str) -> List[Dict[str, Any]]:
        """
        Retrieve all revisions for a specific ticket
        
        Args:
            ticket_id: The Assembla ticket ID
            
        Returns:
            List of revision dictionaries
        """
        try:
            # Try ticket comments first (this is the correct endpoint for your data)
            url = f"{self.base_url}/v1/spaces/{self.space_id}/tickets/{ticket_id}/ticket_comments.json"
            logger.info(f"Fetching revisions for ticket {ticket_id}")
            logger.info(f"Using URL: {url}")
            logger.info(f"Using API key: {self.api_key[:8]}...")
            
            response = self.session.get(url)
            
            if response.status_code == 401:
                logger.error("Authentication failed (401 Unauthorized)")
                logger.error("Please check:")
                logger.error("1. API key and secret are correct")
                logger.error("2. API credentials have proper permissions")
                logger.error("3. Space ID is correct")
                logger.error(f"4. Base URL ({self.base_url}) is correct for your region")
                raise requests.exceptions.HTTPError(f"401 Unauthorized - Authentication failed")
            
            response.raise_for_status()
            
            revisions = response.json()
            
            # If no revisions found with comments endpoint, try the activities endpoint
            if not revisions:
                url = f"{self.base_url}/v1/spaces/{self.space_id}/tickets/{ticket_id}/ticket_activities.json"
                logger.info(f"Trying activities endpoint for ticket {ticket_id}")
                response = self.session.get(url)
                response.raise_for_status()
                revisions = response.json()
            
            logger.info(f"Retrieved {len(revisions)} revisions for ticket {ticket_id}")
            
            return revisions
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Failed to fetch ticket revisions: {e}")
            raise
    
    def get_ticket_details(self, ticket_id: str) -> Dict[str, Any]:
        """
        Get detailed information about a ticket
        
        Args:
            ticket_id: The Assembla ticket ID
            
        Returns:
            Ticket details dictionary
        """
        try:
            url = f"{self.base_url}/v1/spaces/{self.space_id}/tickets/{ticket_id}.json"
            logger.info(f"Fetching details for ticket {ticket_id}")
            
            response = self.session.get(url)
            response.raise_for_status()
            
            ticket = response.json()
            logger.info(f"Retrieved details for ticket {ticket_id}")
            
            return ticket
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Failed to fetch ticket details: {e}")
            raise


class AzureDevOpsAPI:
    """Handler for Azure DevOps API operations"""
    
    def __init__(self, organization: str, project: str, personal_access_token: str):
        self.organization = organization
        self.project = project
        self.pat = personal_access_token
        self.base_url = f"https://dev.azure.com/{organization}/{project}/_apis"
        self.session = requests.Session()
        self.session.auth = ('', personal_access_token)
        self.session.headers.update({
            'Content-Type': 'application/json-patch+json',
            'Accept': 'application/json'
        })
    
    def find_work_item_by_assembla_id(self, assembla_ticket_id: str) -> Optional[int]:
        """
        Find ADO work item by Assembla ticket ID using custom field or tags
        
        Args:
            assembla_ticket_id: The original Assembla ticket ID
            
        Returns:
            ADO work item ID if found, None otherwise
        """
        try:
            # WIQL query to find work item with Assembla ID reference
            wiql_query = {
                "query": f"""
                    SELECT [System.Id]
                    FROM WorkItems
                    WHERE [System.Tags] CONTAINS 'AssemblaID-{assembla_ticket_id}'
                    OR [Custom.AssemblaTicketId] = '{assembla_ticket_id}'
                """
            }
            
            url = f"{self.base_url}/wit/wiql?api-version=7.0"
            response = self.session.post(url, json=wiql_query)
            response.raise_for_status()
            
            result = response.json()
            work_items = result.get('workItems', [])
            
            if work_items:
                work_item_id = work_items[0]['id']
                logger.info(f"Found ADO work item {work_item_id} for Assembla ticket {assembla_ticket_id}")
                return work_item_id
            else:
                logger.warning(f"No ADO work item found for Assembla ticket {assembla_ticket_id}")
                return None
                
        except requests.exceptions.RequestException as e:
            logger.error(f"Failed to search for work item: {e}")
            return None
    
    def add_revision_comment(self, work_item_id: int, revision_data: Dict[str, Any]) -> bool:
        """
        Add a revision comment to an ADO work item
        
        Args:
            work_item_id: The ADO work item ID
            revision_data: Dictionary containing revision information
            
        Returns:
            True if successful, False otherwise
        """
        try:
            # Format revision data into a readable comment
            comment_text = self._format_revision_comment(revision_data)
            
            # Patch operation to add comment
            patch_operations = [
                {
                    "op": "add",
                    "path": "/fields/System.History",
                    "value": comment_text
                }
            ]
            
            url = f"{self.base_url}/wit/workitems/{work_item_id}?api-version=7.0"
            response = self.session.patch(url, json=patch_operations)
            response.raise_for_status()
            
            logger.info(f"Successfully added revision comment to work item {work_item_id}")
            return True
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Failed to add revision comment: {e}")
            return False
    
    def _format_revision_comment(self, revision_data: Dict[str, Any]) -> str:
        """
        Format revision data into a readable comment
        
        Args:
            revision_data: Dictionary containing revision information
            
        Returns:
            Formatted comment string
        """
        # Handle different user name formats
        author = revision_data.get('user_name', 
                                 revision_data.get('user', {}).get('name', 'Unknown'))
        
        # Handle different date formats
        created_date = (revision_data.get('created_on') or 
                       revision_data.get('created_at', 'Unknown date'))
        
        # Get comment and ticket changes
        comment = revision_data.get('comment', '')
        ticket_changes = revision_data.get('ticket_changes', '')
        
        # Parse and format the date
        try:
            if created_date != 'Unknown date':
                parsed_date = datetime.fromisoformat(created_date.replace('Z', '+00:00'))
                formatted_date = parsed_date.strftime('%Y-%m-%d %H:%M:%S UTC')
            else:
                formatted_date = created_date
        except:
            formatted_date = created_date
        
        # Build the formatted comment
        content_parts = []
        
        # Add user comment if it exists
        if comment and comment.strip():
            content_parts.append(f"<strong>Comment:</strong><br/>{self._escape_html(comment)}")
        
        # Parse and add field changes if they exist
        if ticket_changes and ticket_changes.strip() and ticket_changes != "--- []":
            changes_html = self._parse_ticket_changes(ticket_changes)
            if changes_html:
                content_parts.append(f"<strong>Field Changes:</strong><br/>{changes_html}")
        
        # If no content, add a default message
        if not content_parts:
            content_parts.append("<em>Ticket activity (no details available)</em>")
        
        content = "<br/><br/>".join(content_parts)
        
        formatted_comment = f"""
<div style="border-left: 3px solid #0078d4; padding-left: 10px; margin: 10px 0; background-color: #f8f9fa; padding: 10px;">
<strong>🔄 Migrated from Assembla</strong><br/>
<strong>👤 Author:</strong> {self._escape_html(author)}<br/>
<strong>📅 Date:</strong> {formatted_date}<br/>
<strong>🆔 Revision ID:</strong> {revision_data.get('id', 'Unknown')}<br/>
<hr style="margin: 8px 0; border: none; border-top: 1px solid #dee2e6;"/>
{content}
</div>
        """.strip()
        
        return formatted_comment
    
    def _escape_html(self, text: str) -> str:
        """Escape HTML characters in text"""
        if not text:
            return ""
        return (text.replace('&', '&amp;')
                   .replace('<', '&lt;')
                   .replace('>', '&gt;')
                   .replace('"', '&quot;')
                   .replace("'", '&#x27;'))
    
    def _parse_ticket_changes(self, changes_yaml: str) -> str:
        """
        Parse YAML ticket changes into readable HTML
        
        Args:
            changes_yaml: YAML string containing ticket changes
            
        Returns:
            HTML formatted changes
        """
        try:
            try:
                import yaml
            except ImportError:
                logger.warning("PyYAML not installed, showing raw ticket changes")
                return f"<pre style='background: #f6f8fa; padding: 8px; border-radius: 3px; font-size: 12px;'>{self._escape_html(changes_yaml[:500])}</pre>"
            
            # Clean up the YAML string
            changes_yaml = changes_yaml.strip()
            if changes_yaml.startswith('---'):
                changes_yaml = changes_yaml[3:].strip()
            
            if not changes_yaml or changes_yaml == "[]":
                return ""
            
            # Parse YAML
            changes = yaml.safe_load(changes_yaml)
            
            if not changes or not isinstance(changes, list):
                return ""
            
            # Format changes as HTML list
            change_items = []
            for change in changes:
                if isinstance(change, list) and len(change) >= 3:
                    field_name = change[0]
                    old_value = change[1] if change[1] else "<em>empty</em>"
                    new_value = change[2] if change[2] else "<em>empty</em>"
                    
                    # Truncate very long values
                    if len(str(old_value)) > 100:
                        old_value = str(old_value)[:97] + "..."
                    if len(str(new_value)) > 100:
                        new_value = str(new_value)[:97] + "..."
                    
                    change_items.append(
                        f"<li><strong>{self._escape_html(field_name)}:</strong> "
                        f"<span style='color: #d73a49;'>{self._escape_html(str(old_value))}</span> → "
                        f"<span style='color: #28a745;'>{self._escape_html(str(new_value))}</span></li>"
                    )
            
            if change_items:
                return f"<ul style='margin: 5px 0; padding-left: 20px;'>{''.join(change_items)}</ul>"
            else:
                return ""
                
        except Exception as e:
            logger.warning(f"Could not parse ticket changes: {e}")
            # Fallback: show raw changes in a code block
            return f"<pre style='background: #f6f8fa; padding: 8px; border-radius: 3px; font-size: 12px;'>{self._escape_html(changes_yaml[:500])}</pre>"


class MigrationManager:
    """Main class to orchestrate the migration process"""
    
    def __init__(self, config_file: str):
        self.config = configparser.ConfigParser()
        self.config.read(config_file)
        
        # Initialize API handlers
        self.assembla_api = self._init_assembla_api()
        self.ado_api = self._init_ado_api()
    
    def _init_assembla_api(self) -> AssemblaAPI:
        """Initialize Assembla API handler from config"""
        assembla_config = self.config['assembla']
        return AssemblaAPI(
            space_id=assembla_config['space_id'],
            api_key=assembla_config['api_key'],
            api_secret=assembla_config['api_secret'],
            base_url=assembla_config.get('base_url', 'https://api.assembla.com')
        )
    
    def _init_ado_api(self) -> AzureDevOpsAPI:
        """Initialize Azure DevOps API handler from config"""
        ado_config = self.config['azure_devops']
        return AzureDevOpsAPI(
            organization=ado_config['organization'],
            project=ado_config['project'],
            personal_access_token=ado_config['personal_access_token']
        )
    
    def migrate_ticket_revisions(self, assembla_ticket_id: str, target_work_item_id: Optional[int] = None) -> bool:
        """
        Migrate all revisions from an Assembla ticket to ADO work item
        
        Args:
            assembla_ticket_id: The Assembla ticket ID to migrate
            target_work_item_id: Specific ADO work item ID to use (bypasses search)
            
        Returns:
            True if migration was successful, False otherwise
        """
        try:
            logger.info(f"Starting migration for Assembla ticket {assembla_ticket_id}")
            
            # Get ticket details and revisions from Assembla
            ticket_details = self.assembla_api.get_ticket_details(assembla_ticket_id)
            revisions = self.assembla_api.get_ticket_revisions(assembla_ticket_id)
            
            if not revisions:
                logger.info(f"No revisions found for ticket {assembla_ticket_id}")
                return True
            
            # Find or use specified ADO work item
            if target_work_item_id:
                logger.info(f"Using specified ADO work item ID: {target_work_item_id}")
                ado_work_item_id = target_work_item_id
                
                # Verify the work item exists
                if not self._verify_work_item_exists(ado_work_item_id):
                    logger.error(f"Specified ADO work item {ado_work_item_id} does not exist or is not accessible")
                    return False
            else:
                # Find corresponding ADO work item using search
                logger.info(f"Searching for ADO work item linked to Assembla ticket {assembla_ticket_id}")
                ado_work_item_id = self.ado_api.find_work_item_by_assembla_id(assembla_ticket_id)
                
                if not ado_work_item_id:
                    logger.error(f"Could not find corresponding ADO work item for Assembla ticket {assembla_ticket_id}")
                    logger.info("Tip: Use --ado-work-item-id parameter to specify a target work item directly")
                    return False
            
            # Migrate each revision
            success_count = 0
            total_revisions = len(revisions)
            
            for i, revision in enumerate(revisions, 1):
                logger.info(f"Migrating revision {i}/{total_revisions}")
                
                if self.ado_api.add_revision_comment(ado_work_item_id, revision):
                    success_count += 1
                
                # Add a small delay to avoid rate limiting
                time.sleep(0.5)
            
            logger.info(f"Migration completed: {success_count}/{total_revisions} revisions migrated successfully")
            
            return success_count == total_revisions
            
        except Exception as e:
            logger.error(f"Migration failed for ticket {assembla_ticket_id}: {e}")
            return False
    
    def _verify_work_item_exists(self, work_item_id: int) -> bool:
        """
        Verify that a work item exists and is accessible
        
        Args:
            work_item_id: The ADO work item ID to verify
            
        Returns:
            True if work item exists and is accessible, False otherwise
        """
        try:
            url = f"{self.ado_api.base_url}/wit/workitems/{work_item_id}?api-version=7.0"
            response = self.ado_api.session.get(url)
            
            if response.status_code == 200:
                work_item = response.json()
                logger.info(f"Verified work item {work_item_id}: '{work_item.get('fields', {}).get('System.Title', 'No title')}'")
                return True
            elif response.status_code == 404:
                logger.error(f"Work item {work_item_id} not found")
                return False
            else:
                logger.error(f"Error accessing work item {work_item_id}: {response.status_code}")
                return False
                
        except Exception as e:
            logger.error(f"Error verifying work item {work_item_id}: {e}")
            return False


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(description='Migrate Assembla ticket revisions to Azure DevOps')
    parser.add_argument('--config', required=True, help='Path to configuration file')
    parser.add_argument('--ticket-id', required=True, help='Assembla ticket ID to migrate')
    parser.add_argument('--ado-work-item-id', type=int, help='Specific ADO work item ID to post revisions to (bypasses automatic search)')
    parser.add_argument('--dry-run', action='store_true', help='Run without making changes to ADO')
    
    args = parser.parse_args()
    
    try:
        # Initialize migration manager
        migration_manager = MigrationManager(args.config)
        
        if args.dry_run:
            logger.info("DRY RUN MODE - No changes will be made to Azure DevOps")
            # In dry run, we'll just fetch and display the data
            revisions = migration_manager.assembla_api.get_ticket_revisions(args.ticket_id)
            logger.info(f"Would migrate {len(revisions)} revisions")
            
            if args.ado_work_item_id:
                logger.info(f"Would post to ADO work item: {args.ado_work_item_id}")
                # Verify the work item exists in dry run mode
                if migration_manager._verify_work_item_exists(args.ado_work_item_id):
                    logger.info("Target work item verified successfully")
                else:
                    logger.error("Target work item verification failed")
                    return 1
            else:
                logger.info("Would search for linked ADO work item")
            
            for i, revision in enumerate(revisions, 1):
                author = revision.get('user_name', 
                                    revision.get('user', {}).get('name', 'Unknown'))
                created_date = (revision.get('created_on') or 
                               revision.get('created_at', 'Unknown'))
                comment = revision.get('comment', '')
                has_changes = revision.get('ticket_changes', '') not in ['', '--- []']
                
                content_type = []
                if comment and comment.strip():
                    content_type.append("comment")
                if has_changes:
                    content_type.append("field changes")
                
                content_desc = " + ".join(content_type) if content_type else "activity"
                logger.info(f"Revision {i}: {author} at {created_date} ({content_desc})")
        else:
            # Perform actual migration
            success = migration_manager.migrate_ticket_revisions(args.ticket_id, args.ado_work_item_id)
            
            if success:
                logger.info("Migration completed successfully")
                return 0
            else:
                logger.error("Migration failed")
                return 1
                
    except KeyboardInterrupt:
        logger.info("Migration interrupted by user")
        return 1
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        return 1


if __name__ == "__main__":
    exit(main())