"""
Lead capture notifications: SendGrid email + Google Sheets.
Both are fire-and-forget background tasks. Failures are logged, never raised.

Required env vars:
  Email (optional):
    SENDGRID_API_KEY     — get from sendgrid.com (free 100/day)
    FROM_EMAIL           — verified sender address
    LEAD_NOTIFY_EMAIL    — where to receive new lead emails

  Google Sheets (optional):
    GOOGLE_SHEETS_LEAD_SHEET_ID         — spreadsheet ID from URL
    GOOGLE_SHEETS_CREDENTIALS_FILE      — path to service account JSON
    GOOGLE_SHEETS_CREDENTIALS_JSON      — service account JSON as string (alternative)

Setup guide:
  1. Create a Google Sheet. Copy the ID from the URL.
  2. Go to console.cloud.google.com → enable Google Sheets API.
  3. Create a Service Account → download JSON key.
  4. Share the sheet with the service account email (editor).
  5. Set GOOGLE_SHEETS_LEAD_SHEET_ID + GOOGLE_SHEETS_CREDENTIALS_FILE (or _JSON).
"""
import asyncio
import json
import logging
import os
from datetime import datetime, timezone

import httpx

logger = logging.getLogger(__name__)

_SHEETS_SCOPES = ["https://www.googleapis.com/auth/spreadsheets"]
_SHEETS_HEADER = [
    "Timestamp", "Name", "Email", "Phone",
    "Source", "UTM Source", "UTM Medium", "UTM Campaign",
]


async def _send_email(lead: dict) -> None:
    api_key = os.environ.get("SENDGRID_API_KEY", "")
    to_email = os.environ.get("LEAD_NOTIFY_EMAIL", "")
    from_email = os.environ.get("FROM_EMAIL", "noreply@aiLeadGenSystem.com")

    if not api_key or not to_email:
        return

    name = lead.get("name", "Unknown")
    email = lead.get("email", "")
    phone = lead.get("phone") or "—"
    source = lead.get("source", "landing_page")
    ts = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    html = f"""
<h2 style="color:#6366f1">New Lead: {name}</h2>
<table cellpadding="8" style="border-collapse:collapse;font-size:15px">
  <tr><td><b>Name</b></td><td>{name}</td></tr>
  <tr><td><b>Email</b></td><td><a href="mailto:{email}">{email}</a></td></tr>
  <tr><td><b>Phone</b></td><td>{phone}</td></tr>
  <tr><td><b>Source</b></td><td>{source}</td></tr>
  <tr><td><b>UTM</b></td><td>{lead.get("utm_source","")} / {lead.get("utm_medium","")} / {lead.get("utm_campaign","")}</td></tr>
  <tr><td><b>Time</b></td><td>{ts}</td></tr>
</table>
"""

    async with httpx.AsyncClient(timeout=10) as client:
        resp = await client.post(
            "https://api.sendgrid.com/v3/mail/send",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
            json={
                "personalizations": [{"to": [{"email": to_email}]}],
                "from": {"email": from_email},
                "subject": f"🎯 New Lead: {name} via {source}",
                "content": [{"type": "text/html", "value": html}],
            },
        )
        if resp.status_code >= 400:
            logger.warning("SendGrid error %s: %s", resp.status_code, resp.text[:200])


def _write_sheets(lead: dict) -> None:
    sheet_id = os.environ.get("GOOGLE_SHEETS_LEAD_SHEET_ID", "")
    creds_file = os.environ.get("GOOGLE_SHEETS_CREDENTIALS_FILE", "")
    creds_json = os.environ.get("GOOGLE_SHEETS_CREDENTIALS_JSON", "")

    if not sheet_id or (not creds_file and not creds_json):
        return

    from google.oauth2 import service_account
    from googleapiclient.discovery import build

    if creds_json:
        info = json.loads(creds_json)
        creds = service_account.Credentials.from_service_account_info(
            info, scopes=_SHEETS_SCOPES
        )
    else:
        creds = service_account.Credentials.from_service_account_file(
            creds_file, scopes=_SHEETS_SCOPES
        )

    service = build("sheets", "v4", credentials=creds, cache_discovery=False)
    sheet = service.spreadsheets()

    # Ensure header row exists on first run
    try:
        existing = sheet.values().get(
            spreadsheetId=sheet_id, range="Leads!A1:A1"
        ).execute()
        if not existing.get("values"):
            sheet.values().update(
                spreadsheetId=sheet_id,
                range="Leads!A1",
                valueInputOption="USER_ENTERED",
                body={"values": [_SHEETS_HEADER]},
            ).execute()
    except Exception:
        pass

    row = [
        datetime.now(timezone.utc).isoformat(),
        lead.get("name", ""),
        lead.get("email", ""),
        lead.get("phone") or "",
        lead.get("source", "landing_page"),
        lead.get("utm_source") or "",
        lead.get("utm_medium") or "",
        lead.get("utm_campaign") or "",
    ]
    sheet.values().append(
        spreadsheetId=sheet_id,
        range="Leads!A:H",
        valueInputOption="USER_ENTERED",
        body={"values": [row]},
    ).execute()


async def notify_lead_captured(lead: dict) -> None:
    """Fire both email + Sheets. Errors are logged, never propagated."""
    try:
        loop = asyncio.get_event_loop()
        await asyncio.gather(
            _send_email(lead),
            loop.run_in_executor(None, _write_sheets, lead),
            return_exceptions=True,
        )
    except Exception as exc:
        logger.warning("Lead notification error: %s", exc)
