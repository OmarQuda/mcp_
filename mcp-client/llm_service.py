"""
LLM Service for handling different LLM providers
"""
import asyncio
import os
import logging
from typing import Optional
from openai import AsyncOpenAI
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

class VLLMService:
    """
    vLLM Service - completely independent
    """
    
    def __init__(self):
        self.base_url = os.getenv("VLLM_BASE_URL")
        self.model = os.getenv("VLLM_MODEL")
        self.client = None
        
        if self.base_url and self.model:
            self.client = AsyncOpenAI(
                base_url=self.base_url,
                api_key="dummy-key"
            )
            logger.info(f"vLLM service initialized: {self.base_url}")
        else:
            logger.warning("vLLM not configured - missing VLLM_BASE_URL or VLLM_MODEL")
    
    async def test_connection(self) -> bool:
        """Test if vLLM is available"""
        if not self.client or not self.model:
            return False
        
        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": "Test"}],
                max_tokens=5,
                timeout=5.0
            )
            return bool(response.choices[0].message.content)
        except Exception as e:
            logger.warning(f"vLLM connection failed: {str(e)}")
            return False
    
    async def close(self):
        """Close client"""
        if self.client:
            await self.client.close()

class GroqService:
    """
    Groq Service - completely independent
    """
    
    def __init__(self):
        self.api_key = os.getenv("GROQ_API_KEY")
        self.model = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
        self.client = None
        
        if self.api_key:
            self.client = Groq(api_key=self.api_key)
            logger.info("Groq service initialized")
        else:
            logger.warning("Groq not configured - missing GROQ_API_KEY")

# Global services
_vllm_service = None
_groq_service = None

def get_vllm_service() -> VLLMService:
    """Get vLLM service instance"""
    global _vllm_service
    if _vllm_service is None:
        _vllm_service = VLLMService()
    return _vllm_service

def get_groq_service() -> GroqService:
    """Get Groq service instance"""
    global _groq_service
    if _groq_service is None:
        _groq_service = GroqService()
    return _groq_service

async def get_primary_service():
    """Get primary service - try vLLM first, fallback to Groq"""
    vllm = get_vllm_service()
    if vllm.client and await vllm.test_connection():
        logger.info("Using vLLM")
        return vllm
    
    groq = get_groq_service()
    if groq.client:
        logger.info("Using Groq")
        return groq
    
    raise ValueError("No LLM service available") 