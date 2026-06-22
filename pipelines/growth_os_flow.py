from __future__ import annotations

from typing import TypedDict

from langgraph.graph import END, StateGraph

from models.growth import Client
from services.growth_os import build_growth_plan
from services.website_crawler import crawl_website


class GrowthOSState(TypedDict, total=False):
    client: Client
    website_intel: dict
    plan: dict
    errors: list[str]
    current_step: str


async def crawl_node(state: GrowthOSState) -> dict:
    client = state["client"]
    website_intel = await crawl_website(client.website_url)
    return {"website_intel": website_intel, "current_step": "plan"}


async def plan_node(state: GrowthOSState) -> dict:
    client = state["client"]
    plan = build_growth_plan(client, website_intel=state.get("website_intel") or {})
    return {"plan": plan, "current_step": "package"}


async def package_node(state: GrowthOSState) -> dict:
    plan = state.get("plan") or {}
    required = {"website_intel", "business_intel", "seo", "aeo", "geo", "voice_search", "video_search", "ads_social", "analytics", "daily_report"}
    missing = sorted(required - set(plan))
    if missing:
        return {"errors": [f"Missing plan sections: {', '.join(missing)}"], "current_step": "failed"}
    return {"current_step": "done"}


def _build_graph():
    graph = StateGraph(GrowthOSState)
    graph.add_node("crawl", crawl_node)
    graph.add_node("plan", plan_node)
    graph.add_node("package", package_node)
    graph.set_entry_point("crawl")
    graph.add_edge("crawl", "plan")
    graph.add_edge("plan", "package")
    graph.add_edge("package", END)
    return graph.compile()


growth_os_graph = _build_graph()


async def run_growth_os_graph(client: Client) -> dict:
    """Run the Growth OS generation graph and return the final plan state."""
    try:
        state = await growth_os_graph.ainvoke({"client": client, "errors": [], "current_step": "crawl"})
    except Exception as exc:
        website_intel = await crawl_website(client.website_url)
        state = {
            "client": client,
            "website_intel": website_intel,
            "plan": build_growth_plan(client, website_intel=website_intel),
            "errors": [f"langgraph_fallback: {exc}"],
            "current_step": "done",
        }
    return state
