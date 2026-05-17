"""Generate brand-consistent marketing images via HuggingFace Inference API."""
from __future__ import annotations
import asyncio
import logging
from pathlib import Path

from agents.base import BaseAgent, AgentOutput
from tools.image_generator import brand_seed, generate_image

log = logging.getLogger(__name__)

STATIC_DIR = Path(__file__).parent.parent / "static" / "images"

# (key, width, height)
IMAGE_SPECS: list[tuple[str, int, int]] = [
    ("brand_hero",      1024, 1024),   # Landing page hero + OG base
    ("meta_ad",         1024, 1024),   # Meta/Instagram square ad
    ("linkedin_banner", 1024, 576),    # LinkedIn banner (16:9)
    ("tiktok_vertical", 576,  1024),   # TikTok / IG Story / Reels (9:16)
    ("og_image",        1024, 576),    # OpenGraph 1.91:1 — same model, different prompt
]


class ImageGeneratorAgent(BaseAgent):
    async def run(self, task: dict) -> AgentOutput:
        brand_kit = task.get("brand_kit", {})
        creatives  = task.get("creatives", {})
        job_id     = task.get("job_id", "unknown")

        brand_name = brand_kit.get("name", "Brand")
        seed_base  = brand_seed(brand_name)

        colors  = brand_kit.get("colors", {})
        palette = f"primary {colors.get('primary','#6366f1')}, secondary {colors.get('secondary','#818cf8')}, background {colors.get('background','#0f172a')}"
        tone    = brand_kit.get("brand_voice", {}).get("tone", "professional")
        industry= brand_kit.get("industry", "SaaS")
        tagline = brand_kit.get("tagline", "")

        ads = creatives.get("ad_creatives", {})
        meta_brief     = (ads.get("meta",     [{}]) or [{}])[0].get("visual_brief", "")
        linkedin_brief = (ads.get("linkedin", [{}]) or [{}])[0].get("visual_brief", "")

        prompts = {
            "brand_hero": (
                f"Professional marketing hero image for {brand_name}, {industry} brand. "
                f"{tagline}. Color palette: {palette}. "
                f"Modern, clean, high-end brand identity, corporate photography, {tone} aesthetic. "
                "Ultra-high quality, 8k, no text, no watermarks."
            ),
            "meta_ad": (
                meta_brief or
                f"Premium advertising creative for {brand_name}, {industry}. "
                f"Color palette: {palette}. High quality ad photography, compelling visual, modern design."
            ) + " Square format. No text overlay. Professional.",
            "linkedin_banner": (
                linkedin_brief or
                f"Professional LinkedIn banner for {brand_name}, {industry}. "
                f"Color palette: {palette}. Corporate, B2B, sleek, wide landscape."
            ) + " Horizontal landscape. No text. Clean background.",
            "tiktok_vertical": (
                f"Vertical social media creative for {brand_name}, {industry}. "
                f"Color palette: {palette}. Dynamic, bold, eye-catching, mobile-first, Gen-Z appeal. "
                "Vertical portrait format. No text."
            ),
            "og_image": (
                f"Open Graph social share image for {brand_name}, {industry}. "
                f"{tagline}. Color palette: {palette}. "
                "Landscape 1.91:1, clean professional layout, bold visual identity. No text. No watermarks."
            ),
        }

        # Build video storyboard using images as frames
        video_storyboard = {
            "hook_frame":   "brand_hero",      # first 3s — brand hook
            "value_frame":  "meta_ad",         # 3-8s — value proposition visual
            "social_frame": "linkedin_banner", # 8-12s — social proof / testimonial
            "cta_frame":    "tiktok_vertical", # 12-15s — CTA with vertical format
            "description": (
                f"15s video ad for {brand_name}. "
                f"Open with brand_hero (hook), cut to meta_ad (value prop), "
                f"show linkedin_banner (social proof), close with tiktok_vertical (CTA). "
                f"Tone: {tone}. Industry: {industry}."
            ),
        }

        job_dir = STATIC_DIR / job_id
        job_dir.mkdir(parents=True, exist_ok=True)

        images: dict[str, str] = {}

        async def _gen(key: str, w: int, h: int, offset: int) -> None:
            seed   = seed_base + offset
            prompt = prompts[key]
            loop   = asyncio.get_event_loop()
            data   = await loop.run_in_executor(
                None, lambda: generate_image(prompt, seed, w, h)
            )
            if data:
                out = job_dir / f"{key}.png"
                out.write_bytes(data)
                images[key] = f"/static/images/{job_id}/{key}.png"
                log.info("Saved %s for job %s", key, job_id)
            else:
                log.warning("No image returned for %s", key)

        await asyncio.gather(*[
            _gen(key, w, h, i) for i, (key, w, h) in enumerate(IMAGE_SPECS)
        ])

        return AgentOutput(
            status="success" if images else "partial",
            output={
                "images": images,
                "seed": seed_base,
                "video_storyboard": {
                    **video_storyboard,
                    # Resolve frame keys to actual URLs for downstream consumers
                    "frames": {
                        k: images.get(v, "") for k, v in [
                            ("hook_frame",   "brand_hero"),
                            ("value_frame",  "meta_ad"),
                            ("social_frame", "linkedin_banner"),
                            ("cta_frame",    "tiktok_vertical"),
                        ]
                    },
                },
            },
            next_action="build_landing_page",
            confidence=0.9 if images else 0.4,
        )
