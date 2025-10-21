#!/usr/bin/env python3
"""
Test script for the new get_strategic_map MCP tool.
"""

import asyncio
import os
from db import get_strategic_map

async def test_strategic_map_tool():
    """Test the get_strategic_map MCP tool."""
    print("Testing Strategic Map MCP Tool")
    print("=" * 50)
    
    # Check environment variables
    required_vars = ["GENERAL_BASE_URL", "STRATEGIC_BASE_URL", "API_USERNAME", "API_PASSWORD"]
    missing = [var for var in required_vars if not os.getenv(var)]
    
    if missing:
        print(f"Missing environment variables: {', '.join(missing)}")
        print("Please set these variables before testing.")
        return False
    
    try:
        print("Calling get_strategic_map() tool...")
        result = await get_strategic_map()
        
        print("\nTool Response:")
        print("-" * 30)
        print(result)
        
        # Check if the response contains expected sections
        expected_sections = [
            "STRATEGIC MAP",
            "ORGANIZATIONAL IDENTITY", 
            "SWOT ANALYSIS",
            "PESTLE ANALYSIS",
            "STAKEHOLDERS",
            "STRATEGIC PILLARS"
        ]
        
        found_sections = []
        for section in expected_sections:
            if section in result:
                found_sections.append(section)
        
        print(f"\nFound {len(found_sections)}/{len(expected_sections)} expected sections:")
        for section in found_sections:
            print(f"  ✓ {section}")
        
        missing_sections = set(expected_sections) - set(found_sections)
        if missing_sections:
            print("Missing sections:")
            for section in missing_sections:
                print(f"  ✗ {section}")
        
        return len(found_sections) >= 4  # At least 4 sections should be present
        
    except Exception as e:
        print(f"Error testing strategic map tool: {e}")
        import traceback
        traceback.print_exc()
        return False

async def main():
    """Run the test."""
    print("Testing Strategic Map MCP Tool")
    print("=" * 60)
    
    success = await test_strategic_map_tool()
    
    if success:
        print("\nSUCCESS: Strategic Map MCP tool is working correctly!")
        print("The tool is ready to use in your MCP server.")
    else:
        print("\nERROR: Strategic Map MCP tool test failed!")

if __name__ == "__main__":
    asyncio.run(main())
