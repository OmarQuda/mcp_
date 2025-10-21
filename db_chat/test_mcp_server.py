#!/usr/bin/env python3
"""
Test script for the MCP server to verify both tools work correctly.
"""

import asyncio
import json
import os
from db import get_institute_about, list_strategic_plans

async def test_mcp_tools():
    """Test both MCP tools."""
    print("🧪 Testing MCP Server Tools")
    print("=" * 50)
    
    # Test 1: Get Institute About
    print("\n1. Testing get_institute_about()...")
    try:
        about_result = await get_institute_about()
        print(f"✅ Success! Length: {len(about_result)} characters")
        if len(about_result) > 100:
            print(f"Preview: {about_result[:100]}...")
        else:
            print(f"Result: {about_result}")
    except Exception as e:
        print(f"❌ Error: {e}")
    
    # Test 2: List All Strategic Plans (default)
    print("\n2. Testing list_strategic_plans() - All plans (top 5)...")
    try:
        plans_result = await list_strategic_plans(top=5)
        print(f"✅ Success! Length: {len(plans_result)} characters")
        print("First 500 characters:")
        print(plans_result[:500] + "..." if len(plans_result) > 500 else plans_result)
    except Exception as e:
        print(f"❌ Error: {e}")
    
    # Test 3: Filter by Status (Approved = 3)
    print("\n3. Testing list_strategic_plans() - Approved plans only...")
    try:
        approved_result = await list_strategic_plans(status_id=3, top=3)
        print(f"✅ Success! Length: {len(approved_result)} characters")
        print("Preview:")
        print(approved_result[:300] + "..." if len(approved_result) > 300 else approved_result)
    except Exception as e:
        print(f"❌ Error: {e}")
    
    # Test 4: Filter by Type (General = 1)
    print("\n4. Testing list_strategic_plans() - General plans only...")
    try:
        general_result = await list_strategic_plans(type_id=1, top=2)
        print(f"✅ Success! Length: {len(general_result)} characters")
        print("Preview:")
        print(general_result[:300] + "..." if len(general_result) > 300 else general_result)
    except Exception as e:
        print(f"❌ Error: {e}")
    
    # Test 5: Filter by Status (Rejected = 4)
    print("\n5. Testing list_strategic_plans() - Rejected plans...")
    try:
        rejected_result = await list_strategic_plans(status_id=4, top=2)
        print(f"✅ Success! Length: {len(rejected_result)} characters")
        print("Preview:")
        print(rejected_result[:300] + "..." if len(rejected_result) > 300 else rejected_result)
    except Exception as e:
        print(f"❌ Error: {e}")
    
    print("\n" + "=" * 50)
    print("🎉 MCP Tools Testing Complete!")

def test_environment():
    """Check if required environment variables are set."""
    print("🔍 Checking Environment Variables...")
    required_vars = [
        "GENERAL_BASE_URL",
        "STRATEGIC_BASE_URL", 
        "API_USERNAME",
        "API_PASSWORD"
    ]
    
    missing = []
    for var in required_vars:
        value = os.getenv(var)
        if value:
            print(f"✅ {var}: {value[:30]}..." if len(value) > 30 else f"✅ {var}: {value}")
        else:
            print(f"❌ {var}: Not set")
            missing.append(var)
    
    if missing:
        print(f"\n⚠️  Missing environment variables: {', '.join(missing)}")
        print("The MCP server may not work without these.")
    else:
        print("\n✅ All required environment variables are set!")
    
    return len(missing) == 0

async def main():
    """Run all tests."""
    print("🚀 MCP Server Testing Suite")
    print("=" * 60)
    
    # Check environment first
    env_ok = test_environment()
    
    if not env_ok:
        print("\n❌ Environment check failed. Please set missing variables.")
        return
    
    # Test the tools
    await test_mcp_tools()

if __name__ == "__main__":
    asyncio.run(main())
