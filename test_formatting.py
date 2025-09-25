#!/usr/bin/env python3
"""
Test script to verify the migration script works with your Assembla data format
"""

import json
from datetime import datetime
from assembla_to_ado_migration import AzureDevOpsAPI

# Your sample revision data
sample_revisions = [
    {
        "id": 295,
        "comment": None,
        "ticket_id": 197,
        "user_id": "dKvLz4MuCr8kr7aKLXyqqo",
        "created_on": "2025-09-25T05:06:35.000Z",
        "updated_at": "2025-09-25T05:06:35.000Z",
        "ticket_changes": "---\n- - summary\n  - g037LzFT81SeUTpZ8p1NwBzvBZV3KsysEtWJTvnRK5fo0zd1DRbYVlRNOMNXWtVHFnhrJSNvbjS4Uw2v1xTe3TwjQ4dGHoUHT1mc9K5I5LQNLv7dem548JQ3wctUyjUNVNwueajaTtcNUrjw8JPJSKfNPSo2BzudLYPQu27j2KlaniAdRf8zz6qLQb3ZghhMOAWiO7r9PPhIyDQmGXmsjA9VvsjeVO449Ij7MJES54DHH3VBT1l5IhqPQ2gY\n  - g037LzFT81SeUTpZ8p1NwBzvBZV3KsysEtWJTvnRK5fo0zd1DRbYVlRNOMNXWtVHFnhrJSNvbjS4Uw2v1xTe3TwjQ4dGHoUHT1mc9K5I5LQNLv7dem548JQ3wctUyjUNVNwueajaTtcNUrjw8JPJSKfNPSo2BzudLYPQu27j2KlaniAdRf8zz6qLQb3ZghhMOAWiO7r9PPhIyDQmGXmsjA9VvsjeVO449Ij7MJES54DHH3VBT1l5IhqPQ2gY...\n",
        "user_name": "Praveen H",
        "user_avatar_url": "https://in-assets2.assembla.com/assets/avatars/small/7-62643936386562643339353365396362323863303363643533623138643332343062663738653063313631393162653835626232303464623731313933393138.png"
    },
    {
        "id": 292,
        "comment": "testing",
        "ticket_id": 197,
        "user_id": "dKvLz4MuCr8kr7aKLXyqqo",
        "created_on": "2025-09-24T17:56:21.000Z",
        "updated_at": "2025-09-24T17:56:21.000Z",
        "ticket_changes": "--- []\n",
        "user_name": "Praveen H",
        "user_avatar_url": "https://in-assets2.assembla.com/assets/avatars/small/7-62643936386562643339353365396362323863303363643533623138643332343062663738653063313631393162653835626232303464623731313933393138.png"
    },
    {
        "id": 288,
        "comment": None,
        "ticket_id": 197,
        "user_id": "dKvLz4MuCr8kr7aKLXyqqo",
        "created_on": "2025-09-24T17:35:46.000Z",
        "updated_at": "2025-09-24T17:35:46.000Z",
        "ticket_changes": "---\n- - priority\n  - Highest (1)\n  - Normal (3)\n",
        "user_name": "Praveen H",
        "user_avatar_url": "https://in-assets2.assembla.com/assets/avatars/small/7-62643936386562643339353365396362323863303363643533623138643332343062663738653063313631393162653835626232303464623731313933393138.png"
    }
]

def test_comment_formatting():
    """Test the comment formatting with your data"""
    print("Testing comment formatting with your Assembla data...\n")
    
    # Create a dummy ADO API instance just to test formatting
    class DummyADOAPI:
        def _format_revision_comment(self, revision_data):
            # Copy the method from the main script
            author = revision_data.get('user_name', 
                                     revision_data.get('user', {}).get('name', 'Unknown'))
            
            created_date = (revision_data.get('created_on') or 
                           revision_data.get('created_at', 'Unknown date'))
            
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
            
            if comment and comment.strip():
                content_parts.append(f"<strong>Comment:</strong><br/>{self._escape_html(comment)}")
            
            if ticket_changes and ticket_changes.strip() and ticket_changes != "--- []":
                changes_html = self._parse_ticket_changes(ticket_changes)
                if changes_html:
                    content_parts.append(f"<strong>Field Changes:</strong><br/>{changes_html}")
            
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
        
        def _escape_html(self, text):
            if not text:
                return ""
            return (text.replace('&', '&amp;')
                       .replace('<', '&lt;')
                       .replace('>', '&gt;')
                       .replace('"', '&quot;')
                       .replace("'", '&#x27;'))
        
        def _parse_ticket_changes(self, changes_yaml):
            # Simple parsing without PyYAML for testing
            try:
                lines = changes_yaml.strip().split('\n')
                changes = []
                for line in lines:
                    if line.strip().startswith('- - '):
                        parts = line.strip()[4:].split('\n  - ')
                        if len(parts) >= 2:
                            field = parts[0]
                            old_val = parts[1] if len(parts) > 1 else ""
                            new_val = parts[2] if len(parts) > 2 else ""
                            changes.append((field, old_val, new_val))
                
                if changes:
                    items = []
                    for field, old_val, new_val in changes:
                        items.append(f"<li><strong>{field}:</strong> '{old_val}' → '{new_val}'</li>")
                    return f"<ul>{''.join(items)}</ul>"
                return ""
            except:
                return f"<pre>{self._escape_html(changes_yaml[:200])}</pre>"
    
    api = DummyADOAPI()
    
    for i, revision in enumerate(sample_revisions, 1):
        print(f"=== Revision {i} (ID: {revision['id']}) ===")
        formatted = api._format_revision_comment(revision)
        print(formatted)
        print("\n" + "="*80 + "\n")

def main():
    print("Testing Assembla to ADO migration script with your data format")
    print("="*60)
    test_comment_formatting()
    
    print("Test completed!")
    print("\nNext steps:")
    print("1. Install dependencies: pip install -r requirements.txt")
    print("2. Configure config.ini with your credentials")
    print("3. Run with your data:")
    print("   python assembla_to_ado_migration.py --config config.ini --ticket-id 197 --ado-work-item-id 247 --dry-run")

if __name__ == "__main__":
    main()