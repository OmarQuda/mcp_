# external_api_service.py

import os
import logging
from datetime import datetime, timedelta
from typing import Optional, Dict, Any

import httpx
from pydantic import BaseModel, Field
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class AuthRequest(BaseModel):
    username: str
    password: str

class AuthResponse(BaseModel):
    success: bool
    message: Optional[str] = None
    data: Optional[Dict[str, Any]] = None
    statusCode: Optional[int] = None
    correlationId: Optional[str] = None

class InstituteDataItem(BaseModel):
    # Support both PascalCase and camelCase keys
    aboutInstituteAR: Optional[str] = Field(None, alias="AboutInstituteAR")
    aboutInstituteEN: Optional[str] = Field(None, alias="AboutInstituteEN")
    strategicPlanId: Optional[int]     = Field(None, alias="StrategicPlanId")

    class Config:
        extra = "allow"
        populate_by_name = True  # Updated for Pydantic v2

class ExternalAPIService:
    def __init__(
        self,
        general_base_url: Optional[str] = None,
        strategic_base_url: Optional[str] = None
    ):
        # Load URLs from environment or parameters
        self.general_base_url = (general_base_url or os.getenv("GENERAL_BASE_URL", "")).rstrip('/')
        self.strategic_base_url = (strategic_base_url or os.getenv("STRATEGIC_BASE_URL", "")).rstrip('/')
        if not self.general_base_url:
            raise ValueError("GENERAL_BASE_URL not set in environment or parameters")
        if not self.strategic_base_url:
            raise ValueError("STRATEGIC_BASE_URL not set in environment or parameters")

        self.token: Optional[str] = None
        self.token_expires_at: Optional[datetime] = None

        logger.info("Initialized API service with:")
        logger.info(f"  General URL:   {self.general_base_url}")
        logger.info(f"  Strategic URL: {self.strategic_base_url}")

    async def authenticate(self, username: str, password: str) -> Optional[str]:
        """Authenticate and store bearer token (with 1h expiry)."""
        try:
            url = f"{self.general_base_url}/api/Authenticate/login"
            logger.info(f"Authenticating at: {url}")

            payload = AuthRequest(username=username, password=password).dict()
            async with httpx.AsyncClient() as client:
                resp = await client.post(
                    url, json=payload,
                    headers={"Content-Type": "application/json"},
                    timeout=30.0
                )

            if resp.status_code != 200:
                logger.error(f"Login failed {resp.status_code}: {resp.text}")
                return None

            data = resp.json()
            auth = AuthResponse(**data)
            if not auth.success:
                logger.error(f"Auth error: {auth.message}")
                return None

            # Extract token from data field
            token_data = auth.data or {}
            token = token_data.get("token")
            if not token:
                logger.error("No token found in authentication response")
                return None

            self.token = token
            self.token_expires_at = datetime.utcnow() + timedelta(hours=1)
            logger.info("Authentication successful")
            return self.token

        except Exception as e:
            logger.error(f"Unexpected error during authenticate(): {e}")
            return None

    def _token_is_valid(self) -> bool:
        return bool(self.token and self.token_expires_at and datetime.utcnow() < self.token_expires_at)

    async def _ensure_token(self) -> bool:
        """Ensure we have a valid token, re-authenticating if needed."""
        if self._token_is_valid():
            return True

        uname = os.getenv("API_USERNAME")
        pwd = os.getenv("API_PASSWORD")
        logger.info("Token missing/expired, re-authenticating...")
        if not uname or not pwd:
            logger.error("API_USERNAME/API_PASSWORD not set in env")
            return False
        return bool(await self.authenticate(uname, pwd))
############### end of _ensure_token ###############
############### start of get_institute_data ###############
    async def get_institute_data(self) -> Optional[str]:
        """Fetch aboutInstituteAR, handling retries, key‑casing, and multiple records."""
        if not await self._ensure_token():
            logger.error("Cannot fetch institute data without valid token")
            return None

        url = f"{self.strategic_base_url}/api/StrategicAnalysis/GetSPM_AboutInstitute"
        logger.info(f"Fetching institute data from: {url}")

        async with httpx.AsyncClient() as client:
            resp = await client.get(
                url,
                headers={
                    "Authorization": f"Bearer {self.token}",
                    "Content-Type": "application/json"
                },
                timeout=30.0
            )

            # Retry once on 401
            if resp.status_code == 401:
                logger.warning("401 received, refreshing token and retrying")
                self.token = None
                if not await self._ensure_token():
                    return None
                resp = await client.get(
                    url,
                    headers={
                        "Authorization": f"Bearer {self.token}",
                        "Content-Type": "application/json"
                    },
                    timeout=30.0
                )

        if resp.status_code != 200:
            logger.error(f"Failed to fetch institute data: {resp.status_code} {resp.text}")
            return None

        try:
            data = resp.json()
            logger.debug(f"Raw institute data: {data}")

            # If list, pick first non-deleted with content
            if isinstance(data, list):
                for item in data:
                    about = item.get("aboutInstituteAR") or item.get("AboutInstituteAR")
                    deleted = item.get("isDeleted") or item.get("IsDeleted")
                    if about and not deleted:
                        return about
                logger.warning("No non-deleted aboutInstituteAR found in list")
                return None

            # If single object
            if isinstance(data, dict):
                about = data.get("aboutInstituteAR") or data.get("AboutInstituteAR")
                if about:
                    return about
                logger.warning("aboutInstituteAR not present in object")
                return None

            logger.error("Unexpected response format (neither list nor dict)")
            return None

        except Exception as e:
            logger.error(f"Error parsing institute data: {e}")
            return None

    async def get_institute_data_with_auth(self, username: str, password: str) -> Optional[str]:
        """Convenience: authenticate then fetch."""
        if not await self.authenticate(username, password):
            return None
        return await self.get_institute_data()

    def format_for_crewai(self, about: str) -> Dict[str, str]:
        """Format into a CrewAI-friendly dict."""
        return {"text": about}
############### end of get_institute_data ###############
    async def get_strategic_plans(self) -> list[dict[str, Any]]:
        """
        Fetch strategic plans from /api/StrategicAnalysis/GetAllSPM_StrategicPlans
        and return only important fields.
        Mirrors get_institute_data flow (token, 401 retry, 200 check, parse).
        """
        if not await self._ensure_token():
            logger.error("Cannot fetch strategic plans without valid token")
            return []

        url = f"{self.strategic_base_url}/api/StrategicAnalysis/GetAllSPM_StrategicPlans"
        logger.info(f"Fetching strategic plans from: {url}")

        async with httpx.AsyncClient() as client:
            resp = await client.get(
                url,
                headers={
                    "Authorization": f"Bearer {self.token}",
                    "Content-Type": "application/json",
                },
                timeout=30.0,
            )

            if resp.status_code == 401:
                logger.warning("401 received, refreshing token and retrying")
                self.token = None
                if not await self._ensure_token():
                    return []
                resp = await client.get(
                    url,
                    headers={
                        "Authorization": f"Bearer {self.token}",
                        "Content-Type": "application/json",
                    },
                    timeout=30.0,
                )

        if resp.status_code != 200:
            logger.error(f"Failed to fetch strategic plans: {resp.status_code} {resp.text}")
            return []

        try:
            payload = resp.json()
            logger.debug(f"Raw strategic plans response: {payload}")
            
            # Check if response has success field and extract data
            if isinstance(payload, dict):
                if not payload.get("success", True):
                    logger.error(f"API returned success=false: {payload.get('message', 'Unknown error')}")
                    return []
                items = payload.get("data", [])
            else:
                items = payload
                
            if not isinstance(items, list):
                logger.warning("Unexpected strategic plans payload shape - data is not a list")
                return []

            results: list[dict[str, Any]] = []
            for it in items:
                if it.get("isDeleted") is True:
                    continue

                status = it.get("strategicPlanStatus") or {}
                dept = it.get("department") or {}
                entity = it.get("spM_Entity") or {}
                typ = it.get("spM_StrategicPlanTypes") or {}

                results.append({
                    "id": it.get("id"),
                    "nameAr": it.get("strategicPlanNameAr"),
                    "nameEn": it.get("strategicPlanNameEn"),
                    "description": it.get("description"),
                    "fromYear": it.get("fromYear"),
                    "toYear": it.get("toYear"),
                    "statusId": it.get("strategicPlanStatusId"),
                    "statusAr": status.get("descAr"),
                    "statusEn": status.get("descEn"),
                    "departmentId": it.get("departmentId"),
                    "departmentNameAr": dept.get("nameAr"),
                    "departmentNameEn": dept.get("nameEn"),
                    "entityId": it.get("spM_EntityId"),
                    "entityNameAr": entity.get("nameAr"),
                    "entityNameEn": entity.get("nameEn"),
                    "typeId": it.get("spM_StrategicPlanTypesId"),
                    "typeAr": typ.get("descAr"),
                    "typeEn": typ.get("descEn"),
                })

            # Sort by fromYear (newest first)
            results.sort(key=lambda x: x.get("fromYear") or "", reverse=True)
            return results

        except Exception as e:
            logger.error(f"Error parsing strategic plans: {e}")
            return []

############### end of get_strategic_plans ###############

    async def get_strategic_map(self) -> Dict[str, Any]:
        """
        Fetch strategic map data from /api/StrategicAnalysis/strategic-map
        This endpoint requires a special header with value 25.
        Returns the complete strategic map including SWOT, PESTLE, stakeholders, etc.
        """
        if not await self._ensure_token():
            logger.error("Cannot fetch strategic map without valid token")
            return {}

        url = f"{self.strategic_base_url}/api/StrategicAnalysis/strategic-map"
        logger.info(f"Fetching strategic map from: {url}")

        async with httpx.AsyncClient() as client:
            resp = await client.get(
                url,
                headers={
                    "Authorization": f"Bearer {self.token}",
                    "Content-Type": "application/json",
                    "StrategicPlanId": "25"  # Required header with value 25
                },
                timeout=30.0,
            )

            if resp.status_code == 401:
                logger.warning("401 received, refreshing token and retrying")
                self.token = None
                if not await self._ensure_token():
                    return {}
                resp = await client.get(
                    url,
                    headers={
                        "Authorization": f"Bearer {self.token}",
                        "Content-Type": "application/json",
                        "StrategicPlanId": "25"  # Required header with value 25
                    },
                    timeout=30.0,
                )

        if resp.status_code != 200:
            logger.error(f"Failed to fetch strategic map: {resp.status_code} {resp.text}")
            return {}

        try:
            payload = resp.json()
            logger.debug(f"Raw strategic map response: {payload}")
            
            # Check if response has success field and extract data
            if isinstance(payload, dict):
                if not payload.get("success", True):
                    logger.error(f"API returned success=false: {payload.get('message', 'Unknown error')}")
                    return {}
                
                # Return the complete data structure
                data = payload.get("data", {})
                if not data:
                    logger.warning("No data found in strategic map response")
                    return {}
                
                logger.info(f"Successfully fetched strategic map with {len(data.get('swotItems', []))} SWOT categories, "
                           f"{len(data.get('pestleItems', []))} PESTLE categories, "
                           f"{len(data.get('stakeholders', []))} stakeholders, "
                           f"and {len(data.get('pillars', []))} pillars")
                
                return data
            else:
                logger.warning("Unexpected strategic map response format")
                return {}

        except Exception as e:
            logger.error(f"Error parsing strategic map: {e}")
            return {}

############### end of get_strategic_map ###############