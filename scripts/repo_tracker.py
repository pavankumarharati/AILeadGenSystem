#!/usr/bin/env python3
"""
AILeadGenSystem — Open Source Dependency Tracker
Checks latest releases/commits for all tracked repos daily.
Run: python scripts/repo_tracker.py
Schedule: make tracker-start (launchd, daily at 9am)
State: logs/repo_tracker_state.json
"""
import json
import os
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

PROJECT_DIR = Path(__file__).parent.parent.resolve()
STATE_FILE = PROJECT_DIR / "logs" / "repo_tracker_state.json"
LOG_FILE = PROJECT_DIR / "logs" / "repo_tracker.log"

# All open-source repos used by or relevant to AILeadGenSystem
TRACKED_REPOS = [
    # ── Already integrated ──────────────────────────────────────
    {"repo": "mendableai/firecrawl",        "use": "web scraping / brand extraction"},
    {"repo": "PostHog/posthog",             "use": "product analytics"},
    {"repo": "langchain-ai/langchain",      "use": "LLM orchestration"},
    {"repo": "langchain-ai/langgraph",      "use": "pipeline state graph"},
    {"repo": "anthropics/anthropic-sdk-python", "use": "Claude API"},
    {"repo": "tiangolo/fastapi",            "use": "API framework"},
    {"repo": "sqlalchemy/sqlalchemy",       "use": "async ORM"},
    {"repo": "celery/celery",               "use": "task queue"},
    # ── Evaluate / planned ──────────────────────────────────────
    {"repo": "remotion-dev/remotion",       "use": "programmatic video ads"},
    {"repo": "pbakaus/impeccable",          "use": "AI design language / landing pages"},
    {"repo": "pavankumarharati/websitedeveloper", "use": "Next.js landing page templates (own)"},
    # ── Infrastructure ──────────────────────────────────────────
    {"repo": "redis/redis-py",              "use": "Redis client"},
    {"repo": "encode/uvicorn",              "use": "ASGI server"},
]


def _log(level, msg):
    ts = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    line = f"[{ts}] [{level:5s}] {msg}"
    print(line, flush=True)
    with open(LOG_FILE, "a") as f:
        f.write(line + "\n")


def _notify(title, body):
    try:
        subprocess.run(
            ["osascript", "-e",
             f'display notification "{body[:200]}" with title "{title}"'],
            timeout=5, capture_output=True,
        )
    except Exception:
        pass


def _gh(endpoint):
    """Call GitHub CLI API, return parsed JSON or None."""
    r = subprocess.run(
        ["gh", "api", endpoint, "--cache", "1h"],
        capture_output=True, text=True, timeout=30,
    )
    if r.returncode != 0:
        return None
    try:
        return json.loads(r.stdout)
    except Exception:
        return None


def _get_latest(repo):
    """Return dict with latest_release + latest_commit info."""
    # Try release first
    rel = _gh(f"repos/{repo}/releases/latest")
    release_tag = rel.get("tag_name") if rel else None
    release_date = rel.get("published_at", "") if rel else ""

    # Latest commit on default branch
    commits = _gh(f"repos/{repo}/commits?per_page=1")
    commit_sha = None
    commit_date = ""
    if commits and isinstance(commits, list):
        commit_sha = commits[0].get("sha", "")[:8]
        commit_date = (
            commits[0].get("commit", {})
            .get("committer", {})
            .get("date", "")
        )

    return {
        "release": release_tag,
        "release_date": release_date[:10] if release_date else "",
        "commit": commit_sha,
        "commit_date": commit_date[:10] if commit_date else "",
        "checked_at": datetime.now(timezone.utc).isoformat(),
    }


def _load_state():
    if STATE_FILE.exists():
        try:
            return json.loads(STATE_FILE.read_text())
        except Exception:
            pass
    return {}


def _save_state(state):
    STATE_FILE.parent.mkdir(exist_ok=True)
    STATE_FILE.write_text(json.dumps(state, indent=2))


def main():
    LOG_FILE.parent.mkdir(exist_ok=True)
    _log("INFO", "=" * 60)
    _log("INFO", f"Repo tracker sweep — {len(TRACKED_REPOS)} repos")

    state = _load_state()
    updates = []
    errors = []

    for entry in TRACKED_REPOS:
        repo = entry["repo"]
        use = entry["use"]
        prev = state.get(repo, {})

        try:
            current = _get_latest(repo)
        except Exception as exc:
            errors.append(repo)
            _log("WARN", f"{repo}: fetch failed — {exc}")
            continue

        # Detect changes
        changed = []
        if current.get("release") and current["release"] != prev.get("release"):
            changed.append(
                f"release {prev.get('release', 'none')} → {current['release']}"
            )
        if current.get("commit") and current["commit"] != prev.get("commit"):
            changed.append(f"new commits (latest {current['commit']})")

        if changed:
            msg = f"UPDATE {repo} ({use}): {', '.join(changed)}"
            _log("WARN", msg)
            updates.append(msg)
        else:
            _log("INFO", f"  {repo}: up-to-date (release={current.get('release')}, commit={current.get('commit')})")

        state[repo] = current

    _save_state(state)

    # Summary
    if updates:
        summary = f"{len(updates)} repo(s) updated"
        _log("INFO", f"SUMMARY: {summary}")
        detail = "\n".join(updates[:5])
        _notify(f"AILeadGen Deps — {summary}", detail)
    else:
        _log("INFO", "SUMMARY: All repos at known versions. No updates.")

    if errors:
        _log("WARN", f"Failed to fetch: {', '.join(errors)}")

    _log("INFO", f"State saved → {STATE_FILE}")


if __name__ == "__main__":
    main()
