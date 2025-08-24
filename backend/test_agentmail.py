#!/usr/bin/env python3
"""
Test script for AgentMail API integration
Tests the real AgentMail endpoints with the correct API format
"""

import os
import requests
import json
from datetime import datetime
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

API_KEY = os.getenv('AGENTMAIL_API_KEY')
BASE_URL = "https://api.agentmail.to/v0"

def test_agentmail_api():
    """Test AgentMail API with the correct endpoints"""
    
    if not API_KEY:
        print("❌ AGENTMAIL_API_KEY not found in environment variables")
        return False
    
    headers = {
        'Authorization': f'Bearer {API_KEY}',
        'Content-Type': 'application/json'
    }
    
    print("🧪 Testing AgentMail API Integration")
    print("=" * 50)
    print(f"🔑 API Key: {API_KEY[:12]}...")
    print(f"🌐 Base URL: {BASE_URL}")
    print()
    
    # Test 1: Check if we can access the API (try getting inbox info)
    print("📋 Test 1: Testing API connectivity...")
    test_inbox = os.getenv('SYSTEM_INBOX_ID', 'system@agentmail.to')
    
    try:
        response = requests.get(
            f"{BASE_URL}/inboxes/{test_inbox}",
            headers=headers,
            timeout=10
        )
        print(f"   Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"   ✅ Inbox found: {data.get('display_name', 'Unknown')}")
        elif response.status_code == 404:
            print(f"   ⚠️  Inbox not found: {test_inbox}")
        elif response.status_code == 403:
            print(f"   ❌ Access denied - check API key permissions")
        else:
            print(f"   ⚠️  Unexpected response: {response.text}")
            
    except requests.exceptions.RequestException as e:
        print(f"   ❌ Connection error: {e}")
        return False
    
    print()
    
    # Test 2: Try sending a test email
    print("📧 Test 2: Testing email sending...")
    
    # Email payload according to AgentMail API docs
    email_data = {
        "to": ["mom@agentmail.to"],  # Test sending to mom's inbox
        "subject": "🧪 Calypso Test Email",
        "text": f"""Hello from Calypso!

This is a test email sent at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} to verify our AgentMail integration is working correctly.

📅 Calendar Event: Test Event
⏰ Time: Test Time
🤖 Sent by: Calypso Family Coordination System

If you receive this email, the AgentMail integration is working perfectly!

Best regards,
🤖 Calypso AI Assistant""",
        "reply_to": ["noreply@calypso.family"]
    }
    
    sender_inbox = os.getenv('SYSTEM_INBOX_ID', 'system@agentmail.to')
    send_endpoint = f"{BASE_URL}/inboxes/{sender_inbox}/messages/send"
    
    print(f"   📤 Sending from: {sender_inbox}")
    print(f"   📨 Sending to: {email_data['to']}")
    print(f"   🎯 Endpoint: {send_endpoint}")
    
    try:
        response = requests.post(
            send_endpoint,
            headers=headers,
            json=email_data,
            timeout=15
        )
        
        print(f"   Status Code: {response.status_code}")
        print(f"   Response: {response.text}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"   ✅ Email sent successfully!")
            print(f"   📧 Message ID: {result.get('message_id', 'Unknown')}")
            print(f"   📨 Thread ID: {result.get('thread_id', 'Unknown')}")
            return True
        else:
            print(f"   ❌ Email sending failed")
            try:
                error_data = response.json()
                print(f"   Error details: {json.dumps(error_data, indent=2)}")
            except:
                print(f"   Error text: {response.text}")
            return False
            
    except requests.exceptions.RequestException as e:
        print(f"   ❌ Request error: {e}")
        return False

def test_inbox_listing():
    """Test listing available inboxes"""
    
    headers = {
        'Authorization': f'Bearer {API_KEY}',
        'Content-Type': 'application/json'
    }
    
    print()
    print("📋 Test 3: Listing available inboxes...")
    
    try:
        # This endpoint might not exist, but let's try
        response = requests.get(
            f"{BASE_URL}/inboxes",
            headers=headers,
            timeout=10
        )
        
        print(f"   Status Code: {response.status_code}")
        
        if response.status_code == 200:
            inboxes = response.json()
            print(f"   ✅ Found {len(inboxes)} inboxes:")
            for inbox in inboxes:
                if isinstance(inbox, dict):
                    print(f"      - {inbox.get('inbox_id', 'Unknown')} ({inbox.get('display_name', 'No name')})")
                else:
                    print(f"      - {inbox}")  # If it's just a string ID
        else:
            print(f"   ⚠️  Cannot list inboxes: {response.text}")
            
    except requests.exceptions.RequestException as e:
        print(f"   ❌ Error listing inboxes: {e}")

def main():
    """Run all AgentMail tests"""
    print("🚀 AgentMail API Integration Test Suite")
    print("=" * 60)
    
    if not API_KEY:
        print("❌ Missing AGENTMAIL_API_KEY environment variable")
        print("   Please ensure your .env file contains:")
        print("   AGENTMAIL_API_KEY=your_api_key_here")
        return
    
    # Run tests
    email_success = test_agentmail_api()
    test_inbox_listing()
    
    print()
    print("📊 Test Results Summary")
    print("=" * 30)
    print(f"✅ Email sending: {'SUCCESS' if email_success else 'FAILED'}")
    
    if email_success:
        print()
        print("🎉 AgentMail integration is working correctly!")
        print("   The Calypso system can now send real emails to family members.")
    else:
        print()
        print("⚠️  AgentMail integration needs attention:")
        print("   1. Check your API key is valid")
        print("   2. Verify inbox IDs exist in your AgentMail account")
        print("   3. Ensure API permissions are configured correctly")

if __name__ == "__main__":
    main()