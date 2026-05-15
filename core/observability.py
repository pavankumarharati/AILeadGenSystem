"""PostHog + Sentry init — import once at startup."""
import os
import sentry_sdk
import posthog

_posthog_ready = False
_sentry_ready = False


def init_sentry():
    global _sentry_ready
    dsn = os.environ.get("SENTRY_DSN", "")
    if not dsn:
        return
    sentry_sdk.init(
        dsn=dsn,
        traces_sample_rate=0.2,
        environment=os.environ.get("ENV", "development"),
    )
    _sentry_ready = True


def init_posthog():
    global _posthog_ready
    key = os.environ.get("POSTHOG_API_KEY", "")
    if not key:
        return
    posthog.project_api_key = key
    posthog.host = os.environ.get("POSTHOG_HOST", "https://app.posthog.com")
    _posthog_ready = True


def track(event: str, properties: dict, distinct_id: str = "system"):
    if not _posthog_ready:
        return
    try:
        posthog.capture(distinct_id=distinct_id, event=event, properties=properties)
    except Exception:
        pass


def capture_exception(exc: Exception):
    if not _sentry_ready:
        return
    try:
        sentry_sdk.capture_exception(exc)
    except Exception:
        pass
