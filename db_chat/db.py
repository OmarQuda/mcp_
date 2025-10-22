# mcp_server.py
from typing import Optional, List, Dict, Any
import logging
import os
import asyncio

from mcp.server.fastmcp import FastMCP
from external_api_service import ExternalAPIService

# IMPORTANT: no prints to stdout (stdio transport). Use logging (stderr) instead.
logging.basicConfig(level=logging.INFO, stream=None)  # Force to stderr
log = logging.getLogger("mcp")

# Initialize MCP server
mcp = FastMCP("strategic-api")

# Initialize API service - will read from environment variables
try:
    svc = ExternalAPIService()
    log.info("ExternalAPIService initialized successfully")
except Exception as e:
    log.error(f"Failed to initialize ExternalAPIService: {e}")
    svc = None

# DISABLED: @mcp.tool()
# async def get_institute_about() -> str:
#     """Return the Arabic 'about institute' text (first non-deleted record)."""
#     if not svc:
#         return "Error: API service not initialized. Check environment variables."
#     
#     try:
#         about = await svc.get_institute_data()
#         if not about:
#             return "No institute about text found."
#         return about
#     except Exception as e:
#         log.error(f"Error fetching institute data: {e}")
#         return f"Error fetching institute data: {str(e)}"

# DISABLED: @mcp.tool()
# async def list_strategic_plans(
#     status_id: Optional[int] = None,
#     type_id: Optional[int] = None,
#     department_id: Optional[int] = None,
#     top: int = 10
# ) -> str:
#     """List strategic plans with important fields.

#     Args:
#         status_id: Filter by strategicPlanStatusId (e.g., 3=Approved, 4=Rejected, 1=New Request).
#         type_id: Filter by spM_StrategicPlanTypesId (e.g., 1=General, 2=Specific).
#         department_id: Filter by departmentId.
#         top: Max number of rows to return (sorted by fromYear desc).
#     """
#     if not svc:
#         return "Error: API service not initialized. Check environment variables."
#     
#     try:
#         plans: List[Dict[str, Any]] = await svc.get_strategic_plans()
#         if not plans:
#             return "No strategic plans returned from API."

#         def keep(p: Dict[str, Any]) -> bool:
#             if status_id is not None and p.get("statusId") != status_id:
#                 return False
#             if type_id is not None and p.get("typeId") != type_id:
#                 return False
#             if department_id is not None and p.get("departmentId") != department_id:
#                 return False
#             return True

#         filtered = [p for p in plans if keep(p)][:max(top, 0) or 10]
#         if not filtered:
#             return "No strategic plans matched the given filters."

#         # Compact, readable block per plan
#         lines = []
#         for p in filtered:
#             # Format dates nicely
#             from_year = p.get('fromYear', '')[:10] if p.get('fromYear') else 'N/A'
#             to_year = p.get('toYear', '')[:10] if p.get('toYear') else 'N/A'
#             
#             # Handle null department names
#             dept_name = p.get('departmentNameEn') or p.get('departmentNameAr') or 'No Department'
#             
#             block = (
#                 f"ID: {p.get('id')}\n"
#                 f"Name (AR): {p.get('nameAr') or 'N/A'}\n"
#                 f"Name (EN): {p.get('nameEn') or 'N/A'}\n"
#                 f"Period: {from_year} to {to_year}\n"
#                 f"Status: {p.get('statusEn')} ({p.get('statusAr')}) [ID: {p.get('statusId')}]\n"
#                 f"Type: {p.get('typeEn')} ({p.get('typeAr')}) [ID: {p.get('typeId')}]\n"
#                 f"Department: {dept_name} [ID: {p.get('departmentId')}]\n"
#                 f"Entity: {p.get('entityNameEn')} [ID: {p.get('entityId')}]\n"
#                 f"Description: {p.get('description') or 'No description'}"
#             ).strip()
#             lines.append(block)

#         result = f"Found {len(filtered)} strategic plan(s):\n\n" + "\n\n" + "="*50 + "\n\n".join(lines)
#         return result
#         
#     except Exception as e:
#         log.error(f"Error fetching strategic plans: {e}")
#         return f"Error fetching strategic plans: {str(e)}"

@mcp.tool()
async def get_strategic_map() -> str:
    """Get the complete strategic map including SWOT analysis, PESTLE analysis, stakeholders, identity, and pillars.
    
    Returns comprehensive strategic planning data including:
    - SWOT Analysis (Strengths, Weaknesses, Opportunities, Threats)
    - PESTLE Analysis (Political, Economic, Social, Technological, Legal, Environmental)
    - Stakeholders and their needs
    - Organizational identity (vision, mission, values)
    - Strategic pillars with goals and challenges
    """
    if not svc:
        return "Error: API service not initialized. Check environment variables."
    
    try:
        strategic_map = await svc.get_strategic_map()
        if not strategic_map:
            return "No strategic map data found."
        
        # Format the strategic map data for readable output
        lines = []
        lines.append("STRATEGIC MAP")
        lines.append("=" * 50)
        
        # Identity Section
        identity = strategic_map.get("identity", {})
        if identity:
            lines.append("\n📋 ORGANIZATIONAL IDENTITY")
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
            lines.append("\n🎯 SWOT ANALYSIS")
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
            lines.append("\n🌍 PESTLE ANALYSIS")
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
            lines.append("\n👥 STAKEHOLDERS")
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
            lines.append("\n🏛️ STRATEGIC PILLARS")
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
        
        return "\n".join(lines)
        
    except Exception as e:
        log.error(f"Error fetching strategic map: {e}")
        return f"Error fetching strategic map: {str(e)}"

def main():
    """Run the MCP server."""
    log.info("Starting Strategic API MCP Server...")
    log.info("Available tools: get_institute_about, list_strategic_plans, get_strategic_map")
    
    # Check if service is properly initialized
    if not svc:
        log.error("ExternalAPIService not initialized - server may not work properly")
    
    try:
        mcp.run(transport="stdio")
    except Exception as e:
        log.error(f"Error running MCP server: {e}")
        raise

if __name__ == "__main__":
    main()
