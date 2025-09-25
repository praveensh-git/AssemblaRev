#!/usr/bin/env python3
"""
Find available tickets in the Assembla space
"""

import requests
import json

def list_tickets():
    """List tickets in the Canarys-playground space"""
    print("Finding Available Tickets")
    print("=" * 40)
    
    headers = {
        'x-api-key': '986b1a1bf77cb966cd7d',
        'x-api-secret': '8be7e14fe0fa553c344acbbe62e967ed3d00a4ad',
        'Accept': 'application/json'
    }
    
    # Get all tickets
    url = "https://in-api.assembla.com/v1/spaces/Canarys-playground/tickets.json"
    print(f"URL: {url}")
    
    try:
        response = requests.get(url, headers=headers, timeout=15)
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            tickets = response.json()
            print(f"✅ Found {len(tickets)} tickets total")
            
            # Show ticket details
            print(f"\nTicket List:")
            print(f"{'ID':<6} {'Number':<10} {'Summary':<50} {'Status':<15}")
            print(f"-" * 85)
            
            for ticket in tickets[:20]:  # Show first 20
                ticket_id = ticket.get('id', 'N/A')
                number = ticket.get('number', 'N/A')
                summary = ticket.get('summary', 'No summary')[:45] + '...' if len(ticket.get('summary', '')) > 45 else ticket.get('summary', 'No summary')
                status = ticket.get('status', 'Unknown')
                
                print(f"{ticket_id:<6} {number:<10} {summary:<50} {status:<15}")
            
            if len(tickets) > 20:
                print(f"... and {len(tickets) - 20} more tickets")
            
            # Look for ticket with CP-61 or similar
            print(f"\nLooking for tickets with 'CP-61':")
            cp61_tickets = [t for t in tickets if 'CP-61' in str(t.get('number', '')) or 'CP-61' in str(t.get('summary', ''))]
            
            if cp61_tickets:
                for ticket in cp61_tickets:
                    print(f"Found: ID={ticket.get('id')}, Number={ticket.get('number')}, Summary={ticket.get('summary', 'No summary')[:60]}")
            else:
                print("No tickets found with 'CP-61'")
                
            return tickets
        else:
            print(f"❌ Failed: {response.text[:200]}")
            return []
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return []

def check_specific_tickets():
    """Check specific ticket IDs"""
    print(f"\n" + "="*40)
    print("Checking Specific Tickets")
    print("=" * 40)
    
    headers = {
        'x-api-key': '986b1a1bf77cb966cd7d',
        'x-api-secret': '8be7e14fe0fa553c344acbbe62e967ed3d00a4ad',
        'Accept': 'application/json'
    }
    
    # Test tickets that might exist
    test_ids = [61, 197, 1, 2, 3, 5, 10, 50, 100]
    
    for ticket_id in test_ids:
        url = f"https://in-api.assembla.com/v1/spaces/Canarys-playground/tickets/{ticket_id}.json"
        
        try:
            response = requests.get(url, headers=headers, timeout=5)
            if response.status_code == 200:
                ticket = response.json()
                number = ticket.get('number', 'No number')
                summary = ticket.get('summary', 'No summary')[:50]
                print(f"✅ Ticket {ticket_id}: {number} - {summary}")
                
                # Check for comments/revisions
                comments_url = f"https://in-api.assembla.com/v1/spaces/Canarys-playground/tickets/{ticket_id}/ticket_comments.json"
                comments_response = requests.get(comments_url, headers=headers, timeout=5)
                if comments_response.status_code == 200:
                    comments = comments_response.json()
                    print(f"   → Has {len(comments)} revisions")
                
        except Exception as e:
            pass  # Skip errors for this quick check

def main():
    print("Ticket Discovery")
    print("=" * 60)
    
    # List all tickets
    tickets = list_tickets()
    
    # Check specific tickets
    check_specific_tickets()
    
    print(f"\n" + "="*60)
    print("RECOMMENDATION:")
    print("Choose a ticket that exists in your space for testing.")
    print("From your Postman test, ticket 61 works well with 10 revisions.")
    print(f"\nTo test migration with ticket 61:")
    print("python assembla_to_ado_migration.py --config config_your_data.ini --ticket-id 61 --ado-work-item-id 247 --dry-run")

if __name__ == "__main__":
    main()