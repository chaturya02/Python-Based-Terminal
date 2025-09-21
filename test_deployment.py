#!/usr/bin/env python3
"""
Test script for Python Terminal API endpoints
"""

import requests
import json
import time
import sys

def test_health_endpoint(base_url):
    """Test health check endpoint"""
    print("🏥 Testing health endpoint...")
    
    try:
        response = requests.get(f"{base_url}/api/health", timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Health check passed: {data['status']}")
            return True
        else:
            print(f"❌ Health check failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Health check error: {e}")
        return False

def test_execute_endpoint(base_url):
    """Test command execution endpoint"""
    print("\n⚡ Testing execute endpoint...")
    
    test_commands = [
        {
            "name": "Simple echo",
            "command": "echo 'Hello World!'",
            "expected": "Hello World!"
        },
        {
            "name": "List directory",
            "command": "ls",
            "expected": None  # Just check for successful execution
        },
        {
            "name": "Current directory",
            "command": "pwd",
            "expected": None
        },
        {
            "name": "Help command",
            "command": "help",
            "expected": "Available commands"
        }
    ]
    
    all_passed = True
    
    for test in test_commands:
        print(f"  Testing: {test['name']}")
        
        payload = {
            "command": test["command"],
            "session_data": {}
        }
        
        try:
            response = requests.post(f"{base_url}/api/execute", 
                                   json=payload, timeout=30)
            
            if response.status_code == 200:
                data = response.json()
                
                if test["expected"] and test["expected"] not in data.get("output", ""):
                    print(f"    ❌ Unexpected output: {data.get('output', 'No output')}")
                    all_passed = False
                else:
                    print(f"    ✅ {test['name']} passed")
                    
            else:
                print(f"    ❌ {test['name']} failed: {response.status_code}")
                all_passed = False
                
        except Exception as e:
            print(f"    ❌ {test['name']} error: {e}")
            all_passed = False
    
    return all_passed

def test_complete_endpoint(base_url):
    """Test command completion endpoint"""
    print("\n🔍 Testing completion endpoint...")
    
    test_completions = [
        {"command": "l", "should_contain": "ls"},
        {"command": "ec", "should_contain": "echo"},
        {"command": "cd", "should_contain": "cd"}
    ]
    
    all_passed = True
    
    for test in test_completions:
        payload = {"command": test["command"]}
        
        try:
            response = requests.post(f"{base_url}/api/complete", 
                                   json=payload, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                completions = data.get("completions", [])
                
                if any(test["should_contain"] in comp for comp in completions):
                    print(f"  ✅ Completion for '{test['command']}' found")
                else:
                    print(f"  ❌ No completion for '{test['command']}' found")
                    all_passed = False
                    
            else:
                print(f"  ❌ Completion failed: {response.status_code}")
                all_passed = False
                
        except Exception as e:
            print(f"  ❌ Completion error: {e}")
            all_passed = False
    
    return all_passed

def test_ai_suggestions_endpoint(base_url):
    """Test AI suggestions endpoint"""
    print("\n🤖 Testing AI suggestions endpoint...")
    
    test_queries = [
        "list all files",
        "show current directory",
        "create a new folder"
    ]
    
    all_passed = True
    
    for query in test_queries:
        payload = {"query": query}
        
        try:
            response = requests.post(f"{base_url}/api/ai-suggestions", 
                                   json=payload, timeout=15)
            
            if response.status_code == 200:
                data = response.json()
                suggestions = data.get("suggestions", [])
                
                if suggestions:
                    print(f"  ✅ AI suggestions for '{query}' received")
                    # Print first suggestion as example
                    if suggestions:
                        first = suggestions[0]
                        print(f"    → {first.get('command', 'No command')}")
                else:
                    print(f"  ⚠️  No AI suggestions for '{query}'")
                    # This might be expected if AI is not configured
                    
            else:
                print(f"  ❌ AI suggestions failed: {response.status_code}")
                if response.status_code == 500:
                    print("    (This might be expected if GOOGLE_API_KEY is not set)")
                else:
                    all_passed = False
                    
        except Exception as e:
            print(f"  ❌ AI suggestions error: {e}")
            all_passed = False
    
    return all_passed

def test_static_files(base_url):
    """Test static file serving"""
    print("\n📄 Testing static files...")
    
    static_files = [
        {"path": "/", "content_type": "text/html", "should_contain": "<title>Python Terminal</title>"},
        {"path": "/terminal.js", "content_type": "text/javascript", "should_contain": "class VercelTerminal"},
        {"path": "/terminal.css", "content_type": "text/css", "should_contain": "terminal-container"}
    ]
    
    all_passed = True
    
    for file_test in static_files:
        try:
            response = requests.get(f"{base_url}{file_test['path']}", timeout=10)
            
            if response.status_code == 200:
                content = response.text
                content_type = response.headers.get('content-type', '')
                
                if file_test["content_type"] in content_type:
                    print(f"  ✅ Content type for {file_test['path']} correct")
                else:
                    print(f"  ⚠️  Content type for {file_test['path']}: {content_type}")
                
                if file_test["should_contain"] in content:
                    print(f"  ✅ Content for {file_test['path']} looks good")
                else:
                    print(f"  ❌ Expected content not found in {file_test['path']}")
                    all_passed = False
                    
            else:
                print(f"  ❌ Static file {file_test['path']} failed: {response.status_code}")
                all_passed = False
                
        except Exception as e:
            print(f"  ❌ Static file {file_test['path']} error: {e}")
            all_passed = False
    
    return all_passed

def main():
    """Run all tests"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Test Python Terminal deployment')
    parser.add_argument('url', help='Base URL to test (e.g., https://your-app.vercel.app)')
    parser.add_argument('--skip-ai', action='store_true', help='Skip AI tests')
    
    args = parser.parse_args()
    
    base_url = args.url.rstrip('/')
    
    print("🧪 Python Terminal API Test Suite")
    print("=" * 50)
    print(f"Testing: {base_url}")
    print()
    
    tests_passed = 0
    total_tests = 0
    
    # Run all tests
    test_results = []
    
    # Health check
    total_tests += 1
    if test_health_endpoint(base_url):
        tests_passed += 1
        test_results.append("✅ Health Check")
    else:
        test_results.append("❌ Health Check")
    
    # Execute endpoint
    total_tests += 1
    if test_execute_endpoint(base_url):
        tests_passed += 1
        test_results.append("✅ Command Execution")
    else:
        test_results.append("❌ Command Execution")
    
    # Completion endpoint
    total_tests += 1
    if test_complete_endpoint(base_url):
        tests_passed += 1
        test_results.append("✅ Command Completion")
    else:
        test_results.append("❌ Command Completion")
    
    # AI suggestions (optional)
    if not args.skip_ai:
        total_tests += 1
        if test_ai_suggestions_endpoint(base_url):
            tests_passed += 1
            test_results.append("✅ AI Suggestions")
        else:
            test_results.append("❌ AI Suggestions")
    
    # Static files
    total_tests += 1
    if test_static_files(base_url):
        tests_passed += 1
        test_results.append("✅ Static Files")
    else:
        test_results.append("❌ Static Files")
    
    # Summary
    print(f"\n📊 Test Results Summary")
    print("=" * 30)
    for result in test_results:
        print(result)
    
    print(f"\nTests passed: {tests_passed}/{total_tests}")
    
    if tests_passed == total_tests:
        print("🎉 All tests passed! Your terminal is working perfectly.")
        sys.exit(0)
    else:
        print("⚠️  Some tests failed. Check the output above for details.")
        sys.exit(1)

if __name__ == '__main__':
    main()