"""
Test script for the LangGraph RAG Agent Streaming API

This script demonstrates how to test the streaming chat endpoint.
Run this after starting the Django server.

Usage:
    python test_streaming.py
"""

import requests
import json
import sys


def test_streaming_chat():
    """Test the streaming chat API endpoint."""
    
    url = 'http://localhost:8000/api/chat/'
    
    # Test 1: New session (no session_token)
    print("=" * 60)
    print("TEST 1: Creating new session")
    print("=" * 60)
    
    message1 = "What is Django and what are its main features?"
    
    payload = {
        'message': message1
    }
    
    print(f"\nSending message: {message1}\n")
    print("Response stream:")
    print("-" * 60)
    
    try:
        response = requests.post(url, json=payload, stream=True, timeout=60)
        response.raise_for_status()
        
        session_token = None
        full_response = ""
        
        # Process SSE stream
        for line in response.iter_lines():
            if line:
                line = line.decode('utf-8')
                
                if line.startswith('data: '):
                    data = json.loads(line[6:])  # Remove 'data: ' prefix
                    
                    if 'session_token' in data:
                        session_token = data['session_token']
                        print(f"\n[Session Token: {session_token}]")
                        if 'session_id' in data:
                            print(f"[Session ID: {data['session_id']}]\n")
                    
                    elif 'content' in data:
                        content = data['content']
                        print(content, end='', flush=True)
                        full_response += content
                    
                    elif data.get('done'):
                        print("\n\n[Streaming Complete]")
                    
                    elif 'error' in data:
                        print(f"\n[Error: {data['error']}]")
                        return None
        
        print("\n" + "=" * 60)
        print(f"Full response length: {len(full_response)} characters")
        print("=" * 60)
        
        # Test 2: Continue conversation with session token
        if session_token:
            print("\n\nTEST 2: Continuing conversation")
            print("=" * 60)
            
            message2 = "Can you summarize the key points from your previous answer?"
            
            payload2 = {
                'session_token': session_token,
                'message': message2
            }
            
            print(f"\nSending follow-up message: {message2}\n")
            print("Response stream:")
            print("-" * 60)
            
            response2 = requests.post(url, json=payload2, stream=True, timeout=60)
            response2.raise_for_status()
            
            full_response2 = ""
            
            for line in response2.iter_lines():
                if line:
                    line = line.decode('utf-8')
                    
                    if line.startswith('data: '):
                        data = json.loads(line[6:])
                        
                        if 'content' in data:
                            content = data['content']
                            print(content, end='', flush=True)
                            full_response2 += content
                        
                        elif data.get('done'):
                            print("\n\n[Streaming Complete]")
                        
                        elif 'error' in data:
                            print(f"\n[Error: {data['error']}]")
                            break
            
            print("\n" + "=" * 60)
            print(f"Full response length: {len(full_response2)} characters")
            print("=" * 60)
        
        print("\n✅ All tests completed successfully!")
        return True
        
    except requests.exceptions.ConnectionError:
        print("\n❌ Error: Could not connect to server.")
        print("Make sure Django server is running: python manage.py runserver")
        return False
    
    except requests.exceptions.Timeout:
        print("\n❌ Error: Request timed out.")
        return False
    
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def test_invalid_session():
    """Test with invalid session token."""
    print("\n\nTEST 3: Invalid session token")
    print("=" * 60)
    
    url = 'http://localhost:8000/api/chat/'
    
    payload = {
        'session_token': 'invalid-token-123',
        'message': 'Hello'
    }
    
    print("\nSending message with invalid session token...")
    
    try:
        response = requests.post(url, json=payload)
        
        if response.status_code == 404:
            print("✅ Correctly returned 404 for invalid session")
            print(f"Response: {response.json()}")
            return True
        else:
            print(f"❌ Expected 404, got {response.status_code}")
            return False
    
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return False


if __name__ == '__main__':
    print("\n" + "=" * 60)
    print("LangGraph RAG Agent - Streaming API Test")
    print("=" * 60)
    print("\nPrerequisites:")
    print("1. Django server running (python manage.py runserver)")
    print("2. GEMINI_API_KEY set in environment")
    print("3. PostgreSQL with pgvector running")
    print("4. Documents uploaded to the system")
    print("\nStarting tests...\n")
    
    success = test_streaming_chat()
    
    if success:
        test_invalid_session()
    
    print("\n" + "=" * 60)
    print("Test session complete")
    print("=" * 60)
