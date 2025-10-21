"""
Test script for the FastAPI web service
Run this after starting the server with: python app.py
"""
import requests
import time

BASE_URL = "http://localhost:8000"

def test_health():
    """Test health endpoint"""
    print("Testing /health endpoint...")
    response = requests.get(f"{BASE_URL}/health")
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}\n")

def test_tools():
    """Test tools listing endpoint"""
    print("Testing /tools endpoint...")
    response = requests.get(f"{BASE_URL}/tools")
    print(f"Status: {response.status_code}")
    data = response.json()
    print(f"Available tools: {len(data['tools'])}")
    for tool in data['tools']:
        print(f"  - {tool['name']}: {tool['description']}")
    print()

def test_query(query: str):
    """Test query endpoint"""
    print(f"Testing query: '{query}'")
    response = requests.post(
        f"{BASE_URL}/query",
        json={"query": query}
    )
    print(f"Status: {response.status_code}")
    data = response.json()
    if data.get('error'):
        print(f"Error: {data['error']}")
    else:
        print(f"Response: {data['response'][:200]}...")  # First 200 chars
    print()

if __name__ == "__main__":
    print("=" * 60)
    print("MCP Web API Test")
    print("=" * 60)
    print()
    
    try:
        # Wait a bit for server to be ready
        time.sleep(2)
        
        # Test endpoints
        test_health()
        test_tools()
        
        # Test some queries
        queries = [
            "What tools are available?",
            "Tell me about the institute",
            "List the latest 3 strategic plans",
        ]
        
        for query in queries:
            test_query(query)
            time.sleep(1)  # Rate limiting
        
        print("=" * 60)
        print("Tests completed!")
        print("=" * 60)
        
    except requests.exceptions.ConnectionError:
        print("❌ Error: Could not connect to server")
        print("Make sure the server is running: python app.py")
    except Exception as e:
        print(f"❌ Error: {e}")

