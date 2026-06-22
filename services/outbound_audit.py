from __future__ import annotations

from models.outbound import AuditReport, OutreachDraft, Prospect
from services.growth_os import slugify


def score_prospect(prospect: Prospect, website_intel: dict) -> float:
    score = 50.0
    if website_intel.get("status") != "fetched":
        score += 12
    if not website_intel.get("description"):
        score += 10
    if len(website_intel.get("headings") or []) < 2:
        score += 8
    if not website_intel.get("contactHints"):
        score += 8
    if not website_intel.get("schemaTypes"):
        score += 7
    if prospect.industry and prospect.industry.lower() in {"dentist", "med spa", "hvac", "plumber", "roofer"}:
        score += 8
    return min(round(score, 1), 100)


def build_audit_report(prospect: Prospect, website_intel: dict) -> dict:
    business = prospect.business_name
    location = prospect.location or "your local market"
    industry = prospect.industry or "local business"
    missing = []
    if not website_intel.get("description"):
        missing.append("homepage meta description")
    if not website_intel.get("schemaTypes"):
        missing.append("local business schema")
    if not website_intel.get("contactHints"):
        missing.append("clear contact/booking signal")
    if len(website_intel.get("headings") or []) < 2:
        missing.append("service-focused page structure")

    quick_wins = [
        f"Create or improve service pages for high-intent {industry} searches in {location}.",
        "Add stronger click-to-call, booking, and follow-up paths for missed leads.",
        "Add FAQ/schema content that can be understood by Google and AI search.",
        "Start a review request workflow after every completed appointment.",
    ]
    if missing:
        quick_wins.insert(0, f"Fix missing signals: {', '.join(missing[:3])}.")

    report = {
        "headline": f"Free Growth Audit for {business}",
        "summary": f"{business} has opportunities to improve local visibility, lead capture, follow-up, reviews, and content velocity.",
        "prospect": {
            "businessName": business,
            "websiteUrl": prospect.website_url,
            "industry": industry,
            "location": location,
        },
        "websiteIntel": website_intel,
        "score": score_prospect(prospect, website_intel),
        "likelyGaps": missing or ["needs competitor/review validation"],
        "missedLeadRisks": [
            "Visitors may leave without booking if calls/forms are not prominent.",
            "After-hours inquiries may not receive instant follow-up.",
            "Local search visitors may compare competitors before contacting the business.",
        ],
        "quickWins": quick_wins,
        "fourteenDayPlan": [
            "Audit website, Google profile, reviews, competitors, and conversion paths.",
            "Improve website lead capture and service-page messaging.",
            "Install follow-up/review workflows for missed or new leads.",
            "Publish the first local SEO/content/reputation actions and send a weekly report.",
        ],
        "offer": "Website + AI Reception + Growth system for local businesses.",
    }
    return report


def build_outreach_draft(prospect: Prospect, audit: AuditReport | None = None) -> dict:
    business = prospect.business_name
    location = prospect.location or "your area"
    score = None
    if audit and audit.content:
        score = audit.content.get("score")
    score_line = f" The quick score came out to {score}/100." if score else ""
    subject = f"Quick growth audit for {business}"
    body = (
        f"Hi {prospect.contact_name or 'there'},\n\n"
        f"I made a short growth audit for {business} in {location}.{score_line}\n\n"
        "A few things stood out around your website, Google visibility, reviews, and missed appointment opportunities.\n\n"
        "No pitch upfront. Want me to send it over or record a 3-minute walkthrough?\n\n"
        "Best,\n"
        "WebCrew AI"
    )
    return {"channel": "email", "subject": subject, "body": body, "sequence_step": "initial"}


def audit_file_name(prospect: Prospect) -> str:
    return f"{slugify(prospect.business_name)}-growth-audit.json"


def serialize_prospect(prospect: Prospect) -> dict:
    return {
        "id": str(prospect.id),
        "businessName": prospect.business_name,
        "websiteUrl": prospect.website_url,
        "industry": prospect.industry,
        "location": prospect.location,
        "contactName": prospect.contact_name,
        "email": prospect.email,
        "phone": prospect.phone,
        "source": prospect.source,
        "status": prospect.status,
        "score": prospect.score,
        "notes": prospect.notes,
        "createdAt": prospect.created_at.isoformat() if prospect.created_at else None,
    }


def serialize_audit(audit: AuditReport) -> dict:
    return {
        "id": str(audit.id),
        "prospectId": str(audit.prospect_id),
        "status": audit.status,
        "reportType": audit.report_type,
        "title": audit.title,
        "content": audit.content or {},
        "filePath": audit.file_path,
        "createdAt": audit.created_at.isoformat() if audit.created_at else None,
    }


def serialize_draft(draft: OutreachDraft) -> dict:
    return {
        "id": str(draft.id),
        "prospectId": str(draft.prospect_id),
        "channel": draft.channel,
        "subject": draft.subject,
        "body": draft.body,
        "status": draft.status,
        "sequenceStep": draft.sequence_step,
        "createdAt": draft.created_at.isoformat() if draft.created_at else None,
    }
