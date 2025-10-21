#!/usr/bin/env python3
"""
Simple test to call the ExternalAPIService and get JSON from /api/StrategicAnalysis/GetAllSPM_StrategicPlans
"""

import asyncio
import json
import os
from external_api_service import ExternalAPIService

async def test_strategic_plans_api():
    """Test the strategic plans API endpoint and return the JSON response."""
    
    # You need to set these environment variables or replace with actual values
    general_url = os.getenv("GENERAL_BASE_URL", "https://your-general-api-url.com")
    strategic_url = os.getenv("STRATEGIC_BASE_URL", "https://your-strategic-api-url.com") 
    username = os.getenv("API_USERNAME", "your_username")
    password = os.getenv("API_PASSWORD", "your_password")
    
    print(f"Testing API with:")
    print(f"General URL: {general_url}")
    print(f"Strategic URL: {strategic_url}")
    print(f"Username: {username}")
    print("-" * 50)
    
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
        
        # Call the strategic plans endpoint
        print("Calling /api/StrategicAnalysis/GetAllSPM_StrategicPlans...")
        plans = await service.get_strategic_plans()
        
        if plans:
            print(f"SUCCESS! Got {len(plans)} strategic plans")
            
            # Pretty print the JSON response
            print("\n" + "="*60)
            print("JSON RESPONSE:")
            print("="*60)
            
            # Save to file to avoid console encoding issues
            with open("strategic_plans_response.json", "w", encoding="utf-8") as f:
                json.dump(plans, f, indent=2, ensure_ascii=False)
            
            print("Arabic text saved to 'strategic_plans_response.json' (UTF-8 encoded)")
            print("First few plans (English names only for console):")
            print("-" * 40)
            
            for i, plan in enumerate(plans[:5], 1):
                print(f"{i}. ID: {plan['id']}")
                print(f"   Name (EN): {plan['nameEn']}")
                print(f"   Status: {plan['statusEn']}")
                print(f"   Type: {plan['typeEn']}")
                print(f"   Entity: {plan['entityNameEn']}")
                if plan['departmentNameEn']:
                    print(f"   Department: {plan['departmentNameEn']}")
                print(f"   Period: {plan['fromYear']} to {plan['toYear']}")
                print()
            
            return plans
        else:
            print("ERROR: No data returned from API")
            return None
            
    except Exception as e:
        print(f"ERROR: {e}")
        return None

if __name__ == "__main__":
    result = asyncio.run(test_strategic_plans_api())
    
    if result:
        print(f"\nSUCCESS: Test completed successfully! Retrieved {len(result)} strategic plans.")
    else:
        print("\nERROR: Test failed!")
