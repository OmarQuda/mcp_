#!/usr/bin/env python3
"""
Test script for the new get_strategic_map function in external_api_service.py
"""

import asyncio
import json
import os
from external_api_service import ExternalAPIService

async def test_strategic_map_api():
    """Test the strategic map API endpoint."""
    
    # You need to set these environment variables or replace with actual values
    general_url = os.getenv("GENERAL_BASE_URL", "https://your-general-api-url.com")
    strategic_url = os.getenv("STRATEGIC_BASE_URL", "https://your-strategic-api-url.com") 
    username = os.getenv("API_USERNAME", "your_username")
    password = os.getenv("API_PASSWORD", "your_password")
    
    print(f"Testing Strategic Map API with:")
    print(f"General URL: {general_url}")
    print(f"Strategic URL: {strategic_url}")
    print(f"Username: {username}")
    print("-" * 60)
    
    try:
        # Initialize the service
        service = ExternalAPIService(
            general_base_url=general_url,
            strategic_base_url=strategic_url
        )
        
        # Authenticate
        print("Authenticating...")
        token = await service.authenticate(username, password)
        if not token:
            print("ERROR: Authentication failed!")
            return None
        
        print("SUCCESS: Authentication successful!")
        
        # Call the strategic map endpoint
        print("Calling /api/StrategicAnalysis/strategic-map...")
        strategic_map = await service.get_strategic_map()
        
        if strategic_map:
            print(f"SUCCESS! Got strategic map data")
            
            # Print summary of what we received
            print("\n" + "="*60)
            print("STRATEGIC MAP SUMMARY:")
            print("="*60)
            
            # SWOT Analysis
            swot_items = strategic_map.get("swotItems", [])
            print(f"SWOT Categories: {len(swot_items)}")
            for swot in swot_items:
                category_name = swot.get("categoryName", "Unknown")
                items_count = len(swot.get("items", []))
                print(f"  - {category_name}: {items_count} items")
            
            # PESTLE Analysis
            pestle_items = strategic_map.get("pestleItems", [])
            print(f"\nPESTLE Categories: {len(pestle_items)}")
            for pestle in pestle_items:
                category_name = pestle.get("categoryName", "Unknown")
                items_count = len(pestle.get("items", []))
                print(f"  - {category_name}: {items_count} items")
            
            # Stakeholders
            stakeholders = strategic_map.get("stakeholders", [])
            print(f"\nStakeholders: {len(stakeholders)}")
            for stakeholder in stakeholders:
                name = stakeholder.get("name", "Unknown")
                needs_count = len(stakeholder.get("needs", []))
                print(f"  - {name}: {needs_count} needs")
            
            # Identity
            identity = strategic_map.get("identity", {})
            if identity:
                print(f"\nIdentity:")
                print(f"  - About: {len(identity.get('about', ''))} characters")
                print(f"  - Vision: {len(identity.get('vision', ''))} characters")
                print(f"  - Mission: {len(identity.get('mission', ''))} characters")
                print(f"  - Values: {len(identity.get('values', []))} items")
            
            # Pillars
            pillars = strategic_map.get("pillars", [])
            print(f"\nPillars: {len(pillars)}")
            for pillar in pillars:
                name = pillar.get("name", "Unknown")
                goals_count = len(pillar.get("goals", []))
                challenges_count = len(pillar.get("challenges", []))
                print(f"  - {name}: {goals_count} goals, {challenges_count} challenges")
            
            # Save to file for detailed inspection
            with open("strategic_map_response.json", "w", encoding="utf-8") as f:
                json.dump(strategic_map, f, indent=2, ensure_ascii=False)
            
            print(f"\nFull response saved to 'strategic_map_response.json'")
            
            return strategic_map
        else:
            print("ERROR: No data returned from API")
            return None
            
    except Exception as e:
        print(f"ERROR: {e}")
        import traceback
        traceback.print_exc()
        return None

async def main():
    """Run the test."""
    print("Testing Strategic Map API Endpoint")
    print("=" * 60)
    
    result = await test_strategic_map_api()
    
    if result:
        print(f"\nSUCCESS: Test completed successfully!")
        print("The strategic map endpoint is working correctly.")
    else:
        print("\nERROR: Test failed!")

if __name__ == "__main__":
    asyncio.run(main())
