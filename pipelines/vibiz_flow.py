"""
Vibiz-style flow: URL/description → brand → creatives → images → landing page → campaigns → posts → LIVE

State machine:
  input → brand_extract → generate_creatives → generate_images
        → build_landing_page → launch_campaigns → schedule_posts → done
"""
from __future__ import annotations
from typing import TypedDict, Annotated
import operator
from langgraph.graph import StateGraph, END


class VibizState(TypedDict):
    # inputs
    url: str
    description: str
    budget_usd: float
    platforms: list[str]
    owner_email: str
    workspace_id: str
    job_id: str

    # outputs built up through nodes
    brand_kit: dict
    creatives: dict   # includes creatives.images after generate_images node
    landing_page: dict
    campaigns: dict
    schedule: dict

    # control
    errors: Annotated[list, operator.add]
    current_step: str
    completed_steps: Annotated[list, operator.add]


# ── Nodes ────────────────────────────────────────────────────────────────────

async def brand_extract_node(state: VibizState) -> dict:
    from agents.brand_extractor import BrandExtractorAgent
    from core.observability import track
    agent = BrandExtractorAgent()
    result = await agent.run({
        "url": state.get("url", ""),
        "description": state.get("description", ""),
    })
    track("agent_completed", {"agent": "brand_extract", "status": result.status,
          "workspace_id": state.get("workspace_id")}, state.get("owner_email", "system"))
    if result.status == "failed":
        return {"errors": [f"brand_extract: {result.output}"], "current_step": "failed"}
    return {
        "brand_kit": result.output,
        "current_step": "generate_creatives",
        "completed_steps": ["brand_extract"],
    }


async def generate_creatives_node(state: VibizState) -> dict:
    from agents.creative_generator import CreativeGeneratorAgent
    agent = CreativeGeneratorAgent()
    result = await agent.run({
        "brand_kit": state["brand_kit"],
        "platforms": state.get("platforms", ["linkedin", "instagram", "tiktok", "twitter"]),
    })
    if result.status == "failed":
        return {"errors": [f"generate_creatives: {result.output}"], "current_step": "failed"}
    return {
        "creatives": result.output,
        "current_step": "generate_images",
        "completed_steps": ["generate_creatives"],
    }


async def generate_images_node(state: VibizState) -> dict:
    from agents.image_generator_agent import ImageGeneratorAgent
    agent = ImageGeneratorAgent()
    result = await agent.run({
        "brand_kit": state.get("brand_kit", {}),
        "creatives": state.get("creatives", {}),
        "job_id": state.get("job_id", "unknown"),
    })
    # Merge images into existing creatives dict (non-destructive)
    updated_creatives = {**state.get("creatives", {}), "images": result.output.get("images", {})}
    return {
        "creatives": updated_creatives,
        "current_step": "build_landing_page",
        "completed_steps": ["generate_images"],
    }


async def build_landing_page_node(state: VibizState) -> dict:
    from agents.landing_page_builder import LandingPageBuilderAgent
    agent = LandingPageBuilderAgent()
    result = await agent.run({
        "brand_kit": state["brand_kit"],
        "images": state.get("creatives", {}).get("images", {}),
    })
    if result.status == "failed":
        return {"errors": [f"build_landing_page: {result.output}"], "current_step": "failed"}
    return {
        "landing_page": result.output,
        "current_step": "launch_campaigns",
        "completed_steps": ["build_landing_page"],
    }


async def launch_campaigns_node(state: VibizState) -> dict:
    from agents.campaign_launcher import CampaignLauncherAgent
    agent = CampaignLauncherAgent()
    result = await agent.run({
        "brand_kit": state["brand_kit"],
        "creatives": state.get("creatives", {}),
        "budget_usd": state.get("budget_usd", 500),
        "platforms": state.get("platforms", ["meta", "google"]),
        "landing_page_url": state.get("landing_page", {}).get("meta", {}).get("url", ""),
    })
    if result.status == "failed":
        return {"errors": [f"launch_campaigns: {result.output}"], "current_step": "failed"}
    return {
        "campaigns": result.output,
        "current_step": "schedule_posts",
        "completed_steps": ["launch_campaigns"],
    }


async def schedule_posts_node(state: VibizState) -> dict:
    from agents.post_scheduler import PostSchedulerAgent
    agent = PostSchedulerAgent()
    social_posts = state.get("creatives", {}).get("social_posts", {})
    result = await agent.run({"social_posts": social_posts})
    return {
        "schedule": result.output,
        "current_step": "done",
        "completed_steps": ["schedule_posts"],
    }


# ── Routing ──────────────────────────────────────────────────────────────────

def route(state: VibizState) -> str:
    step = state.get("current_step", "brand_extract")
    if step == "failed" or state.get("errors"):
        return END
    routing = {
        "generate_creatives": "generate_creatives",
        "generate_images":    "generate_images",
        "build_landing_page": "build_landing_page",
        "launch_campaigns":   "launch_campaigns",
        "schedule_posts":     "schedule_posts",
        "done": END,
    }
    return routing.get(step, END)


# ── Graph ────────────────────────────────────────────────────────────────────

def build_vibiz_graph() -> StateGraph:
    graph = StateGraph(VibizState)

    graph.add_node("brand_extract",      brand_extract_node)
    graph.add_node("generate_creatives", generate_creatives_node)
    graph.add_node("generate_images",    generate_images_node)
    graph.add_node("build_landing_page", build_landing_page_node)
    graph.add_node("launch_campaigns",   launch_campaigns_node)
    graph.add_node("schedule_posts",     schedule_posts_node)

    graph.set_entry_point("brand_extract")
    graph.add_conditional_edges("brand_extract",      route)
    graph.add_conditional_edges("generate_creatives", route)
    graph.add_conditional_edges("generate_images",    route)
    graph.add_conditional_edges("build_landing_page", route)
    graph.add_conditional_edges("launch_campaigns",   route)
    graph.add_edge("schedule_posts", END)

    return graph.compile()


vibiz_graph = build_vibiz_graph()


async def run_vibiz(
    url: str = "",
    description: str = "",
    budget_usd: float = 500,
    platforms: list[str] | None = None,
    owner_email: str = "",
    workspace_id: str = "",
    job_id: str = "",
    on_step_complete=None,
) -> dict:
    """Entry point: fire once, get everything back. Calls on_step_complete after each node."""
    initial_state: VibizState = {
        "url": url,
        "description": description,
        "budget_usd": budget_usd,
        "platforms": platforms or ["meta", "google", "linkedin", "tiktok"],
        "owner_email": owner_email,
        "workspace_id": workspace_id,
        "job_id": job_id,
        "brand_kit": {},
        "creatives": {},
        "landing_page": {},
        "campaigns": {},
        "schedule": {},
        "errors": [],
        "current_step": "brand_extract",
        "completed_steps": [],
    }

    final_state = initial_state.copy()
    async for step_output in vibiz_graph.astream(initial_state):
        for node_name, node_state in step_output.items():
            existing_steps = final_state.get("completed_steps", [])
            final_state.update(node_state)
            if "completed_steps" in node_state:
                final_state["completed_steps"] = existing_steps + node_state["completed_steps"]
            if on_step_complete:
                try:
                    on_step_complete(node_name, final_state)
                except Exception:
                    pass

    return {
        "brand_kit":       final_state.get("brand_kit"),
        "creatives":       final_state.get("creatives"),
        "landing_page":    final_state.get("landing_page"),
        "campaigns":       final_state.get("campaigns"),
        "schedule":        final_state.get("schedule"),
        "completed_steps": final_state.get("completed_steps", []),
        "errors":          final_state.get("errors", []),
        "status": "complete" if not final_state.get("errors") else "partial",
    }
