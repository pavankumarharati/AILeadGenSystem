from __future__ import annotations

import json
import os
import re
from pathlib import Path
from urllib.parse import urlparse

from models.growth import (
    AnalyticsSignal,
    Client,
    DailyReport,
    GrowthAgent,
    GrowthAsset,
    GrowthIntegrationEvent,
    GrowthMemoryFact,
    ScheduledGrowthAction,
)


AGENT_DEFINITIONS = [
    ("Business Intelligence", "Extract positioning, services, audience, offers, competitors, and tone."),
    ("SEO", "Build local and transactional keyword, page, metadata, schema, and linking plans."),
    ("AEO", "Package answer-engine FAQs, featured-snippet answers, and Q&A structures."),
    ("GEO", "Create AI-readable entity facts, semantic relationships, and authority signals."),
    ("Voice Search", "Generate near-me questions, concise spoken answers, and speakable schema ideas."),
    ("Video Search", "Generate YouTube, Reels, TikTok hooks, metadata, captions, thumbnails, and CTAs."),
    ("Ads", "Generate Google, Meta, and TikTok campaign structures and copy."),
    ("Social", "Generate posts and short-form distribution ideas."),
    ("Analytics", "Generate signals, diagnosis, and measurement plan."),
    ("Memory", "Maintain business facts, offers, audience, and historical recommendations."),
]


def slugify(value: str) -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9]+", "-", value.lower()).strip("-")
    return cleaned or "client"


def infer_name_from_url(website_url: str) -> str:
    host = urlparse(website_url).netloc or website_url
    host = host.replace("www.", "").split(":")[0]
    first = host.split(".")[0] or "local business"
    return " ".join(part.capitalize() for part in re.split(r"[-_]+", first))


def default_client_payload(website_url: str, business_name: str | None, industry: str | None, location: str | None) -> dict:
    name = business_name or infer_name_from_url(website_url)
    resolved_industry = industry or "dentist"
    resolved_location = location or "Austin, TX"
    return {
        "business_name": name,
        "industry": resolved_industry,
        "location": resolved_location,
        "audience": "Local patients comparing trustworthy providers, urgent care availability, insurance acceptance, and cosmetic outcomes.",
        "tone": "calm, expert, local, reassuring",
        "slug": slugify(f"{name}-{resolved_location}"),
    }


def build_growth_plan(client: Client, website_intel: dict | None = None) -> dict:
    business = client.business_name
    location = client.location or "local area"
    industry = client.industry or "dentist"
    website_intel = website_intel or {}
    extracted_services = website_intel.get("serviceHints") or []
    services = extracted_services[:6] or ["Invisalign", "teeth whitening", "root canal", "dental implants", "emergency dentist", "family dentistry"]
    homepage_title = website_intel.get("title") or business
    homepage_description = website_intel.get("description") or ""
    headings = website_intel.get("headings") or []
    local_queries = [
        f"dentist near me",
        f"best dentist in {location}",
        f"Invisalign {location}",
        f"teeth whitening {location}",
        f"root canal near me",
        f"emergency dentist {location}",
    ]

    business_intel = {
        "summary": f"{business} is positioned as a local {industry} practice serving patients in {location}.",
        "website_summary": {
            "homepage_title": homepage_title,
            "meta_description": homepage_description,
            "key_headings": headings[:8],
            "contact_hints": website_intel.get("contactHints") or [],
            "schema_types": website_intel.get("schemaTypes") or [],
        },
        "services": services,
        "audience": client.audience,
        "offers": ["new patient exam", "cosmetic smile consultation", "same-week emergency appointments"],
        "competitors": [f"{location} family dental clinics", "DSO-backed dental offices", "cosmetic dentistry specialists"],
        "keywords": local_queries,
        "faqs": [
            "Do you accept new patients?",
            "How much does Invisalign cost?",
            "Can I get a same-day emergency appointment?",
            "Is teeth whitening safe?",
        ],
        "tone": client.tone,
    }

    seo = {
        "primary_keywords": local_queries,
        "secondary_keywords": ["cosmetic dentist", "family dentist", "preventive dentistry", "dental cleaning", "crown replacement"],
        "transactional_keywords": ["book dentist appointment", "Invisalign consultation", "emergency dental care"],
        "meta": [
            {"page": "Home", "title": f"{business} | Dentist in {location}", "description": f"Book trusted dental care in {location}. Invisalign, whitening, emergency visits, and family dentistry."},
            {"page": "Invisalign", "title": f"Invisalign in {location} | {business}", "description": "Clear aligner consultation, pricing guidance, and treatment options from a local dental team."},
        ],
        "service_pages": [f"{service} in {location}" for service in services],
        "internal_links": ["Home -> Services", "Services -> Invisalign", "Blog -> Emergency Dentist", "FAQ -> Booking"],
        "schema": ["Dentist", "LocalBusiness", "Service", "FAQPage", "Review", "BreadcrumbList"],
    }

    aeo = {
        "short_answers": [
            {"question": "What is the best dentist near me?", "answer": f"The best dentist near you should offer transparent pricing, strong reviews, emergency availability, and comprehensive care. {business} serves patients in {location}."},
            {"question": "How long does teeth whitening take?", "answer": "Most in-office whitening visits take about 60 to 90 minutes, with results visible the same day."},
        ],
        "featured_snippets": [
            "Invisalign uses clear removable aligners to gradually move teeth without metal braces.",
            "A root canal removes infected pulp, cleans the tooth, and seals it to prevent extraction.",
        ],
        "faq_ideas": business_intel["faqs"],
        "schema_guidance": ["Use FAQPage for service FAQs", "Use QAPage for answer hub pages", "Use speakable markup for concise voice answers"],
    }

    geo = {
        "entity_profile": {
            "name": business,
            "category": "Dentist",
            "location": location,
            "services": services,
            "facts": [f"{business} provides local dental services in {location}", "Offers cosmetic, family, and emergency dentistry"],
        },
        "authority_pages": ["About the dentist", "Insurance and financing", "Patient reviews", "Before and after gallery"],
        "citation_targets": ["Google Business Profile", "Apple Business Connect", "Bing Places", "Yelp", "Healthgrades", "Zocdoc"],
        "semantic_relationships": ["dentist -> Invisalign", "dentist -> root canal", "cosmetic dentistry -> teeth whitening"],
    }

    voice = {
        "near_me_questions": [
            f"Who is open for emergency dental care near me in {location}?",
            "Where can I get Invisalign near me?",
            "What dentist near me does teeth whitening?",
        ],
        "answers": [
            "For emergency dental care, call a local dentist that offers same-day appointments, clear pricing, and urgent pain relief.",
            "Invisalign consultations usually include a scan, treatment estimate, timeline, and financing options.",
        ],
        "schema_ideas": ["Speakable", "FAQPage", "LocalBusiness"],
    }

    video = {
        "titles": [
            f"How Invisalign Works at {business}",
            "Teeth Whitening: What Patients Should Know",
            f"Emergency Dentist in {location}: When to Call",
        ],
        "hooks": ["Your tooth pain should not wait until Monday.", "Thinking about Invisalign? Start with these three checks.", "Whitening is simple, but not every stain is the same."],
        "descriptions": ["Short educational video for local patients comparing dental options."],
        "hashtags": ["#dentist", "#invisalign", "#teethwhitening", "#emergencydentist"],
        "chapters": ["0:00 Problem", "0:15 Treatment options", "0:45 Cost and timeline", "1:10 Book a consultation"],
        "thumbnail_ideas": ["Before/after smile crop", "Dentist holding clear aligner", "Pain scale graphic"],
        "ctas": ["Book a consultation", "Call for same-day care", "Ask about financing"],
    }

    ads_social = {
        "google_ads": {
            "ad_groups": ["Emergency Dentist", "Invisalign", "Teeth Whitening", "Family Dentist"],
            "negatives": ["free", "school", "jobs", "DIY", "training"],
            "rsa_copy": [
                {"headline": f"Dentist in {location}", "description": "Book trusted local dental care with flexible appointment options."},
                {"headline": "Same-Week Dental Appointments", "description": "Invisalign, whitening, emergency care, and family dentistry."},
            ],
        },
        "meta": {
            "audiences": ["recent movers", "parents within 10 miles", "cosmetic dentistry interests", "website retargeting"],
            "copy": ["A better smile starts with one local consultation.", "Tooth pain? Same-week appointments may be available."],
        },
        "tiktok": {
            "hooks": ["POV: you finally booked the dental visit you have been delaying.", "Three signs your tooth pain needs a dentist."],
            "scripts": ["Problem -> quick explanation -> local CTA", "Myth -> correction -> booking CTA"],
        },
        "social_posts": ["Patient FAQ post", "Invisalign myth post", "Emergency care checklist", "Review request campaign"],
    }

    analytics = {
        "traffic": 420,
        "leads": 18,
        "impressions": 12400,
        "ctr": 3.8,
        "cpa": 42,
        "rankings": {"dentist near me": 12, f"Invisalign {location}": 18, f"teeth whitening {location}": 15},
        "voice_opportunities": voice["near_me_questions"],
        "video_opportunities": video["titles"],
        "diagnosis": "Highest immediate upside is local service-page coverage, Google Business Profile freshness, and emergency dentist ads.",
    }

    daily_report = {
        "summary": f"{business} has clear local search opportunity across emergency, Invisalign, and whitening demand in {location}.",
        "wins": ["Local dental intent is high", "Multiple service-page opportunities identified", "Voice and video topics map to patient questions"],
        "risks": ["GBP review velocity may lag competitors", "Emergency keywords likely have higher CPC", "Service pages need stronger location relevance"],
        "recommendations": ["Publish Invisalign and emergency dentist pages", "Add FAQ schema to service pages", "Launch exact-match emergency search campaign", "Record three short FAQ videos"],
        "next_actions": ["Create service page briefs", "Update Google Business Profile services", "Draft RSA ads", "Prepare daily lead report"],
    }

    return {
        "website_intel": website_intel,
        "business_intel": business_intel,
        "seo": seo,
        "aeo": aeo,
        "geo": geo,
        "voice_search": voice,
        "video_search": video,
        "ads_social": ads_social,
        "analytics": analytics,
        "daily_report": daily_report,
    }


def write_artifacts(client: Client, plan: dict) -> list[dict]:
    base = Path(os.environ.get("GENERATED_ROOT", "generated")) / client.slug
    base.mkdir(parents=True, exist_ok=True)
    written = []
    for key, content in plan.items():
        path = base / f"{key}.json"
        path.write_text(json.dumps(content, indent=2), encoding="utf-8")
        written.append({"asset_type": key, "title": key.replace("_", " ").title(), "file_path": str(path), "content": content})
    return written


def build_memory_facts(client: Client, plan: dict) -> list[dict]:
    business = plan.get("business_intel", {})
    geo = plan.get("geo", {})
    seo = plan.get("seo", {})
    website = plan.get("website_intel", {})
    return [
        {
            "fact_type": "business_profile",
            "source": "growth_plan",
            "confidence": 0.9,
            "content": {
                "businessName": client.business_name,
                "industry": client.industry,
                "location": client.location,
                "summary": business.get("summary"),
                "services": business.get("services", []),
                "tone": business.get("tone"),
            },
        },
        {
            "fact_type": "search_market",
            "source": "growth_plan",
            "confidence": 0.85,
            "content": {
                "keywords": business.get("keywords", []),
                "servicePages": seo.get("service_pages", []),
                "entityProfile": geo.get("entity_profile", {}),
            },
        },
        {
            "fact_type": "website_intel",
            "source": website.get("crawlProvider", "firecrawl"),
            "confidence": 0.75 if website.get("status") == "fetched" else 0.35,
            "content": website,
        },
    ]


def build_scheduled_actions(plan: dict) -> list[dict]:
    report = plan.get("daily_report", {})
    seo = plan.get("seo", {})
    video = plan.get("video_search", {})
    ads = plan.get("ads_social", {})
    next_actions = report.get("next_actions", [])
    planned = [
        {
            "action_type": "daily_report",
            "title": "Send daily growth report",
            "schedule": "daily",
            "payload": {"recommendations": report.get("recommendations", []), "nextActions": next_actions},
        },
        {
            "action_type": "seo_publish_queue",
            "title": "Prepare service-page briefs",
            "schedule": "manual",
            "payload": {"servicePages": seo.get("service_pages", [])},
        },
        {
            "action_type": "video_queue",
            "title": "Prepare short-form FAQ videos",
            "schedule": "weekly",
            "payload": {"titles": video.get("titles", []), "hooks": video.get("hooks", [])},
        },
        {
            "action_type": "ads_review",
            "title": "Review search ad groups",
            "schedule": "manual",
            "payload": ads.get("google_ads", {}),
        },
    ]
    return planned


def build_report_from_signal(client: Client, signal: AnalyticsSignal, provider: str) -> dict:
    ctr = signal.ctr or 0
    leads = signal.leads or 0
    rankings = signal.rankings or {}
    weak_rankings = [kw for kw, rank in rankings.items() if isinstance(rank, (int, float)) and rank > 10]
    recommendations = []
    if weak_rankings:
        recommendations.append(f"Improve pages targeting: {', '.join(weak_rankings[:3])}.")
    if ctr < 3:
        recommendations.append("Rewrite low-CTR titles and meta descriptions for high-impression pages.")
    if leads < 10:
        recommendations.append("Add stronger calls to action and track form/phone conversions.")
    if not recommendations:
        recommendations.append("Maintain publishing cadence and monitor conversion quality.")
    return {
        "summary": f"{client.business_name} analytics updated from {provider}. Leads: {int(leads)}, CTR: {round(ctr, 2)}%.",
        "wins": ["Analytics ingestion completed", "Latest metrics are now reflected in the dashboard"],
        "risks": [f"{kw} is still outside top 10" for kw in weak_rankings[:3]] or ["No critical ranking risk detected"],
        "recommendations": recommendations,
        "next_actions": ["Review analytics deltas", "Prioritize next content/action queue", "Check conversion tracking quality"],
    }


def serialize_client(client: Client) -> dict:
    return {
        "id": str(client.id),
        "websiteUrl": client.website_url,
        "businessName": client.business_name,
        "industry": client.industry,
        "location": client.location,
        "audience": client.audience,
        "tone": client.tone,
        "status": client.status,
        "slug": client.slug,
        "createdAt": client.created_at.isoformat() if client.created_at else None,
    }


def serialize_agent(agent: GrowthAgent) -> dict:
    return {"id": str(agent.id), "clientId": str(agent.client_id), "name": agent.name, "focus": agent.focus, "status": agent.status, "outputSummary": agent.output_summary}


def serialize_asset(asset: GrowthAsset) -> dict:
    return {"id": str(asset.id), "clientId": str(asset.client_id), "assetType": asset.asset_type, "title": asset.title, "status": asset.status, "filePath": asset.file_path, "content": asset.content}


def serialize_signal(signal: AnalyticsSignal) -> dict:
    return {
        "id": str(signal.id),
        "clientId": str(signal.client_id),
        "traffic": signal.traffic,
        "leads": signal.leads,
        "impressions": signal.impressions,
        "ctr": signal.ctr,
        "cpa": signal.cpa,
        "rankings": signal.rankings or {},
        "voiceOpportunities": signal.voice_opportunities or [],
        "videoOpportunities": signal.video_opportunities or [],
        "diagnosis": signal.diagnosis,
    }


def serialize_report(report: DailyReport) -> dict:
    return {
        "id": str(report.id),
        "clientId": str(report.client_id),
        "summary": report.summary,
        "wins": report.wins or [],
        "risks": report.risks or [],
        "recommendations": report.recommendations or [],
        "nextActions": report.next_actions or [],
        "createdAt": report.created_at.isoformat() if report.created_at else None,
    }


def serialize_memory_fact(fact: GrowthMemoryFact) -> dict:
    return {
        "id": str(fact.id),
        "clientId": str(fact.client_id),
        "factType": fact.fact_type,
        "source": fact.source,
        "confidence": fact.confidence,
        "content": fact.content or {},
        "createdAt": fact.created_at.isoformat() if fact.created_at else None,
    }


def serialize_scheduled_action(action: ScheduledGrowthAction) -> dict:
    return {
        "id": str(action.id),
        "clientId": str(action.client_id),
        "actionType": action.action_type,
        "title": action.title,
        "status": action.status,
        "schedule": action.schedule,
        "payload": action.payload or {},
        "createdAt": action.created_at.isoformat() if action.created_at else None,
    }


def serialize_integration_event(event: GrowthIntegrationEvent) -> dict:
    return {
        "id": str(event.id),
        "clientId": str(event.client_id),
        "provider": event.provider,
        "eventType": event.event_type,
        "status": event.status,
        "payload": event.payload or {},
        "createdAt": event.created_at.isoformat() if event.created_at else None,
    }
