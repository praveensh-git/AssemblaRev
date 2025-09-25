#!/usr/bin/env python3
"""
Connection test script for Assembla API
"""

import configparser
import sys
from assembla_to_ado_migration import AssemblaAPI, AzureDevOpsAPI

def test_assembla_connection(config_file: str):
    """Test Assembla API connection"""
    print("Testing Assembla API connection...")
    print("=" * 50)
    
    try:
        config = configparser.ConfigParser()
        config.read(config_file)
        
        assembla_config = config['assembla']
        
        # Display config (without secrets)
        print(f"Space ID: {assembla_config['space_id']}")
        print(f"Base URL: {assembla_config['base_url']}")
        print(f"API Key: {assembla_config['api_key'][:8]}...")
        print(f"API Secret: {assembla_config['api_secret'][:8]}...")
        print()
        
        # Create API instance
        assembla_api = AssemblaAPI(
            space_id=assembla_config['space_id'],
            api_key=assembla_config['api_key'],
            api_secret=assembla_config['api_secret'],
            base_url=assembla_config['base_url']
        )
        
        # Test connection
        if assembla_api.test_connection():
            print("✅ Assembla connection successful!")
            return True
        else:
            print("❌ Assembla connection failed!")
            return False
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_ado_connection(config_file: str):
    """Test Azure DevOps API connection"""
    print("\nTesting Azure DevOps API connection...")
    print("=" * 50)
    
    try:
        config = configparser.ConfigParser()
        config.read(config_file)
        
        ado_config = config['azure_devops']
        
        # Display config (without token)
        print(f"Organization: {ado_config['organization']}")
        print(f"Project: {ado_config['project']}")
        print(f"PAT: {ado_config['personal_access_token'][:8]}...")
        print()
        
        # Create API instance
        ado_api = AzureDevOpsAPI(
            organization=ado_config['organization'],
            project=ado_config['project'],
            personal_access_token=ado_config['personal_access_token']
        )
        
        # Test by verifying work item 247
        print("Testing work item access (ID: 247)...")
        
        # Create a minimal test to verify ADO connection
        try:
            url = f"https://dev.azure.com/{ado_config['organization']}/{ado_config['project']}/_apis/wit/workitems/247?api-version=7.0"
            response = ado_api.session.get(url)
            
            if response.status_code == 200:
                work_item = response.json()
                print(f"✅ Found work item: {work_item['fields']['System.Title']}")
                print("✅ Azure DevOps connection successful!")
                return True
            elif response.status_code == 401:
                print("❌ Authentication failed - check your Personal Access Token")
                return False
            elif response.status_code == 403:
                print("❌ Access forbidden - token may not have work item permissions")
                return False
            elif response.status_code == 404:
                print("❌ Work item 247 not found or no access")
                return False
            else:
                print(f"❌ Unexpected response: {response.status_code}")
                return False
                
        except Exception as e:
            print(f"❌ Connection error: {e}")
            return False
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def main():
    config_file = "config_your_data.ini"
    
    print("Connection Test for Assembla to ADO Migration")
    print("=" * 60)
    print()
    
    # Test both connections
    assembla_ok = test_assembla_connection(config_file)
    ado_ok = test_ado_connection(config_file)
    
    print("\n" + "=" * 60)
    print("SUMMARY:")
    print(f"Assembla API: {'✅ OK' if assembla_ok else '❌ FAILED'}")
    print(f"Azure DevOps API: {'✅ OK' if ado_ok else '❌ FAILED'}")
    
    if assembla_ok and ado_ok:
        print("\n✅ All connections successful! Ready for migration.")
        print("\nNext step:")
        print("python assembla_to_ado_migration.py --config config_your_data.ini --ticket-id 197 --ado-work-item-id 247 --dry-run")
    else:
        print("\n❌ Some connections failed. Please fix the issues above.")
        
    return 0 if (assembla_ok and ado_ok) else 1

if __name__ == "__main__":
    sys.exit(main())