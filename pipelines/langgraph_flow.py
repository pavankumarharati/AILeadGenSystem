from langgraph.graph import StateGraph, END
from typing import TypedDict, Annotated
import operator


class LeadGenState(TypedDict):
    goal: str
    leads: Annotated[list, operator.add]
    content: Annotated[list, operator.add]
    outreach_sequences: Annotated[list, operator.add]
    analytics: dict
    errors: Annotated[list, operator.add]
    iteration: int


async def orchestrate_node(state: LeadGenState) -> dict:
    from agents.orchestrator import OrchestratorAgent
    agent = OrchestratorAgent()
    result = await agent.run({"goal": state["goal"]})
    return {"iteration": state.get("iteration", 0) + 1}


async def hunt_leads_node(state: LeadGenState) -> dict:
    from agents.lead_hunter import LeadHunterAgent
    agent = LeadHunterAgent()
    result = await agent.run({"goal": state["goal"]})
    return {"leads": [result.output]}


async def create_content_node(state: LeadGenState) -> dict:
    from agents.content_creator import ContentCreatorAgent
    agent = ContentCreatorAgent()
    result = await agent.run({"goal": state["goal"], "leads": state.get("leads", [])})
    return {"content": [result.output]}


async def outreach_node(state: LeadGenState) -> dict:
    from agents.outreach import OutreachAgent
    agent = OutreachAgent()
    results = []
    for lead in state.get("leads", [])[:10]:
        result = await agent.run({"lead": lead, "goal": state["goal"]})
        results.append(result.output)
    return {"outreach_sequences": results}


async def analytics_node(state: LeadGenState) -> dict:
    from agents.analytics import AnalyticsAgent
    agent = AnalyticsAgent()
    result = await agent.run({
        "leads_count": len(state.get("leads", [])),
        "content_count": len(state.get("content", [])),
        "outreach_count": len(state.get("outreach_sequences", [])),
    })
    return {"analytics": result.output}


def should_continue(state: LeadGenState) -> str:
    if state.get("iteration", 0) >= 10:
        return END
    if state.get("errors"):
        return END
    return "hunt_leads"


def build_graph() -> StateGraph:
    graph = StateGraph(LeadGenState)

    graph.add_node("orchestrate", orchestrate_node)
    graph.add_node("hunt_leads", hunt_leads_node)
    graph.add_node("create_content", create_content_node)
    graph.add_node("outreach", outreach_node)
    graph.add_node("analytics", analytics_node)

    graph.set_entry_point("orchestrate")
    graph.add_conditional_edges("orchestrate", should_continue)
    graph.add_edge("hunt_leads", "create_content")
    graph.add_edge("create_content", "outreach")
    graph.add_edge("outreach", "analytics")
    graph.add_edge("analytics", END)

    return graph.compile()


leadgen_graph = build_graph()
