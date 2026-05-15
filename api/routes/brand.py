from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional

router = APIRouter(prefix="/api/v1/brand", tags=["brand"])


class BrandExtractRequest(BaseModel):
    url: Optional[str] = None
    description: Optional[str] = None


@router.post("/extract")
async def extract_brand(req: BrandExtractRequest):
    if not req.url and not req.description:
        raise HTTPException(400, "Provide url or description")
    from agents.brand_extractor import BrandExtractorAgent
    agent = BrandExtractorAgent()
    result = await agent.run({"url": req.url, "description": req.description})
    return result.model_dump()


@router.post("/creatives")
async def generate_creatives(brand_kit: dict):
    from agents.creative_generator import CreativeGeneratorAgent
    agent = CreativeGeneratorAgent()
    result = await agent.run({"brand_kit": brand_kit})
    return result.model_dump()


@router.post("/landing-page")
async def build_landing_page(brand_kit: dict):
    from agents.landing_page_builder import LandingPageBuilderAgent
    agent = LandingPageBuilderAgent()
    result = await agent.run({"brand_kit": brand_kit})
    return result.model_dump()
