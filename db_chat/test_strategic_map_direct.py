#!/usr/bin/env python3
"""
Direct test of the strategic map functionality without MCP dependencies.
"""

import asyncio
import os
from external_api_service import ExternalAPIService

async def test_strategic_map_formatting():
    """Test the strategic map data formatting logic."""
    print("Testing Strategic Map Data Formatting")
    print("=" * 50)
    
    # Check environment variables
    required_vars = ["GENERAL_BASE_URL", "STRATEGIC_BASE_URL", "API_USERNAME", "API_PASSWORD"]
    missing = [var for var in required_vars if not os.getenv(var)]
    
    if missing:
        print(f"Missing environment variables: {', '.join(missing)}")
        print("Please set these variables before testing.")
        return False
    
    try:
        # Initialize service and get data
        service = ExternalAPIService()
        strategic_map = await service.get_strategic_map()
        
        if not strategic_map:
            print("No strategic map data returned")
            return False
        
        # Format the data (same logic as in the MCP tool)
        lines = []
        lines.append("STRATEGIC MAP")
        lines.append("=" * 50)
        
        # Identity Section
        identity = strategic_map.get("identity", {})
        if identity:
            lines.append("\nORGANIZATIONAL IDENTITY")
            lines.append("-" * 30)
            if identity.get("about"):
                lines.append(f"About: {identity['about'][:200]}..." if len(identity['about']) > 200 else f"About: {identity['about']}")
            if identity.get("vision"):
                lines.append(f"Vision: {identity['vision']}")
            if identity.get("mission"):
                lines.append(f"Mission: {identity['mission']}")
            if identity.get("values"):
                lines.append(f"Values: {', '.join(identity['values'])}")
        
        # SWOT Analysis
        swot_items = strategic_map.get("swotItems", [])
        if swot_items:
            lines.append("\nSWOT ANALYSIS")
            lines.append("-" * 30)
            for swot in swot_items:
                category_name = swot.get("categoryName", "Unknown")
                items = swot.get("items", [])
                lines.append(f"\n{category_name.upper()} ({len(items)} items):")
                for item in items[:3]:  # Show first 3 items
                    code = item.get("code", "")
                    text = item.get("text", "")[:100] + "..." if len(item.get("text", "")) > 100 else item.get("text", "")
                    lines.append(f"  {code}: {text}")
                if len(items) > 3:
                    lines.append(f"  ... and {len(items) - 3} more items")
        
        # PESTLE Analysis
        pestle_items = strategic_map.get("pestleItems", [])
        if pestle_items:
            lines.append("\nPESTLE ANALYSIS")
            lines.append("-" * 30)
            for pestle in pestle_items:
                category_name = pestle.get("categoryName", "Unknown")
                items = pestle.get("items", [])
                lines.append(f"\n{category_name.upper()} ({len(items)} items):")
                for item in items:
                    code = item.get("code", "")
                    text = item.get("text", "")[:100] + "..." if len(item.get("text", "")) > 100 else item.get("text", "")
                    lines.append(f"  {code}: {text}")
        
        # Stakeholders
        stakeholders = strategic_map.get("stakeholders", [])
        if stakeholders:
            lines.append("\nSTAKEHOLDERS")
            lines.append("-" * 30)
            for stakeholder in stakeholders:
                name = stakeholder.get("name", "Unknown")
                needs = stakeholder.get("needs", [])
                lines.append(f"\n{name} ({len(needs)} needs):")
                for need in needs[:3]:  # Show first 3 needs
                    need_text = need.get("needText", "")
                    lines.append(f"  • {need_text}")
                if len(needs) > 3:
                    lines.append(f"  • ... and {len(needs) - 3} more needs")
        
        # Strategic Pillars
        pillars = strategic_map.get("pillars", [])
        if pillars:
            lines.append("\nSTRATEGIC PILLARS")
            lines.append("-" * 30)
            for pillar in pillars:
                name = pillar.get("name", "Unknown")
                goals = pillar.get("goals", [])
                challenges = pillar.get("challenges", [])
                lines.append(f"\n{name}:")
                lines.append(f"  Goals: {len(goals)}")
                for goal in goals[:2]:  # Show first 2 goals
                    goal_name = goal.get("name", "")
                    lines.append(f"    • {goal_name}")
                if len(goals) > 2:
                    lines.append(f"    • ... and {len(goals) - 2} more goals")
                
                lines.append(f"  Challenges: {len(challenges)}")
                for challenge in challenges:
                    challenge_name = challenge.get("name", "")
                    lines.append(f"    • {challenge_name}")
        
        formatted_result = "\n".join(lines)
        
        print("\nFormatted Strategic Map Output:")
        print("=" * 60)
        
        # Save to file to avoid console encoding issues
        with open("strategic_map_formatted.txt", "w", encoding="utf-8") as f:
            f.write(formatted_result)
        
        print("Formatted output saved to 'strategic_map_formatted.txt' (UTF-8 encoded)")
        print("Preview (first 500 characters):")
        print(formatted_result[:500].encode('ascii', 'replace').decode('ascii'))
        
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
            if section in formatted_result:
                found_sections.append(section)
        
        print(f"\n\nValidation Results:")
        print(f"Found {len(found_sections)}/{len(expected_sections)} expected sections:")
        for section in found_sections:
            print(f"  SUCCESS: {section}")
        
        missing_sections = set(expected_sections) - set(found_sections)
        if missing_sections:
            print("Missing sections:")
            for section in missing_sections:
                print(f"  ERROR: {section}")
        
        return len(found_sections) >= 4  # At least 4 sections should be present
        
    except Exception as e:
        print(f"Error testing strategic map formatting: {e}")
        import traceback
        traceback.print_exc()
        return False

async def main():
    """Run the test."""
    print("Testing Strategic Map MCP Tool Logic")
    print("=" * 60)
    
    success = await test_strategic_map_formatting()
    
    if success:
        print("\nSUCCESS: Strategic Map formatting logic is working correctly!")
        print("The MCP tool should work properly when integrated.")
    else:
        print("\nERROR: Strategic Map formatting test failed!")

if __name__ == "__main__":
    asyncio.run(main())
