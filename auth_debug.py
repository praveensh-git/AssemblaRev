#!/usr/bin/env python3
"""
Test different Assembla authentication methods
"""

import requests
import json
from requests.auth import HTTPBasicAuth
from base64 import b64encode

def test_auth_methods():
    """Test different authentication approaches for Assembla"""
    
    API_KEY = "986b1a1bf77cb966cd7d"
    API_SECRET = "8be7e14fe0fa553c344acbbe62e967ed3d00a4ad"
    SPACE_ID = "b8x0vKMuKr8kr7aKLXyqqo"
    BASE_URL = "https://api.assembla.com"
    
    methods = [
        {
            "name": "Method 1: HTTPBasicAuth(api_key, api_secret)",
            "setup": lambda s: setattr(s, 'auth', HTTPBasicAuth(API_KEY, API_SECRET))
        },
        {
            "name": "Method 2: HTTPBasicAuth(api_key, '') - Key only",
            "setup": lambda s: setattr(s, 'auth', HTTPBasicAuth(API_KEY, ''))
        },
        {
            "name": "Method 3: Manual Authorization header",
            "setup": lambda s: s.headers.update({
                'Authorization': f'Basic {b64encode(f"{API_KEY}:{API_SECRET}".encode()).decode()}'
            })
        },
        {
            "name": "Method 4: X-Api-Key header",
            "setup": lambda s: s.headers.update({
                'X-Api-Key': API_KEY,
                'X-Api-Secret': API_SECRET
            })
        },
        {
            "name": "Method 5: Query parameters",
            "setup": lambda s: None,  # Will add params in URL
            "url_params": f"?api_key={API_KEY}&api_secret={API_SECRET}"
        },
        {
            "name": "Method 6: User:Password format",
            "setup": lambda s: setattr(s, 'auth', HTTPBasicAuth(f"{API_KEY}@example.com", API_SECRET))
        }
    ]
    
    print("Testing Assembla Authentication Methods")
    print("=" * 60)
    
    for method in methods:
        print(f"\n🔍 {method['name']}")
        print("-" * 50)
        
        try:
            session = requests.Session()
            session.headers.update({
                'Content-Type': 'application/json',
                'Accept': 'application/json',
                'User-Agent': 'AssemblaToADO-Migration/1.0'
            })
            
            # Apply auth method
            method['setup'](session)
            
            # Build URL
            url = f"{BASE_URL}/v1/spaces/{SPACE_ID}.json"
            if method.get('url_params'):
                url += method['url_params']
            
            print(f"URL: {url}")
            if hasattr(session, 'auth') and session.auth:
                print(f"Auth: {session.auth.username}:{'*'*len(session.auth.password)}")
            if 'Authorization' in session.headers:
                print(f"Authorization header: {session.headers['Authorization'][:20]}...")
            if 'X-Api-Key' in session.headers:
                print(f"API Key header: {session.headers['X-Api-Key']}")
            
            response = session.get(url, timeout=10)
            
            print(f"Status: {response.status_code}")
            
            if response.status_code == 200:
                print("✅ SUCCESS! Authentication worked!")
                space_data = response.json()
                print(f"Space name: {space_data.get('name', 'Unknown')}")
                return method
            else:
                error_text = response.text[:150]
                print(f"❌ Failed: {error_text}")
                
        except Exception as e:
            print(f"❌ Error: {e}")
    
    return None

def test_user_info():
    """Test getting user information first"""
    print(f"\n🔍 Testing User Information Endpoint")
    print("-" * 50)
    
    API_KEY = "986b1a1bf77cb966cd7d"
    API_SECRET = "8be7e14fe0fa553c344acbbe62e967ed3d00a4ad"
    
    try:
        session = requests.Session()
        session.auth = HTTPBasicAuth(API_KEY, API_SECRET)
        session.headers.update({
            'Content-Type': 'application/json',
            'Accept': 'application/json'
        })
        
        # Try to get user info instead of space info
        url = "https://api.assembla.com/v1/user.json"
        print(f"URL: {url}")
        
        response = session.get(url, timeout=10)
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            print("✅ User endpoint works!")
            user_data = response.json()
            print(f"User: {user_data.get('login', 'Unknown')}")
            return True
        else:
            print(f"❌ Failed: {response.text[:150]}")
            return False
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def main():
    print("Assembla Authentication Debugging")
    print("=" * 70)
    
    # Test user info first (simpler endpoint)
    user_works = test_user_info()
    
    if not user_works:
        # If user endpoint fails, try different auth methods
        working_method = test_auth_methods()
        
        if working_method:
            print(f"\n✅ Working method: {working_method['name']}")
        else:
            print(f"\n❌ All authentication methods failed.")
            print(f"\nPossible issues:")
            print(f"1. API keys are incorrect or expired")
            print(f"2. Account doesn't have API access enabled") 
            print(f"3. Space ID is wrong")
            print(f"4. Different authentication flow needed")
    else:
        print(f"\n✅ Basic authentication works - issue might be with space access")

if __name__ == "__main__":
    main()