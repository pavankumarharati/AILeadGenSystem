from __future__ import annotations
import json
from datetime import datetime, timedelta
from agents.base import BaseAgent, AgentOutput


BEST_TIMES = {
    "linkedin":  [("Tuesday", 10), ("Wednesday", 9), ("Thursday", 8)],
    "instagram": [("Monday", 19), ("Wednesday", 18), ("Friday", 17)],
    "tiktok":    [("Friday", 19), ("Saturday", 20), ("Tuesday", 18)],
    "twitter":   [("Monday", 9),  ("Wednesday", 8), ("Thursday", 9)],
    "facebook":  [("Wednesday", 13), ("Thursday", 14), ("Friday", 11)],
    "pinterest": [("Saturday", 20), ("Sunday", 21), ("Friday", 19)],
    "reddit":    [("Monday", 9), ("Saturday", 10), ("Sunday", 12)],
    "youtube":   [("Saturday", 12), ("Sunday", 11), ("Friday", 15)],
}


class PostSchedulerAgent(BaseAgent):
    async def run(self, task: dict) -> AgentOutput:
        social_posts = task.get("social_posts", {})
        start_date = task.get("start_date", datetime.utcnow().isoformat())
        cadence_days = task.get("cadence_days", 3)

        base_dt = datetime.fromisoformat(start_date.replace("Z", ""))
        schedule = []
        day_offset = 0

        for platform, posts in social_posts.items():
            best = BEST_TIMES.get(platform, [("Monday", 10)])
            for i, post in enumerate(posts if isinstance(posts, list) else []):
                day_name, hour = best[i % len(best)]
                post_dt = base_dt + timedelta(days=day_offset)
                # advance to correct weekday
                target_weekday = ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"].index(day_name)
                days_ahead = (target_weekday - post_dt.weekday()) % 7
                post_dt = post_dt + timedelta(days=days_ahead)
                post_dt = post_dt.replace(hour=hour, minute=0, second=0)

                schedule.append({
                    "platform": platform,
                    "variant": post.get("variant", f"{i+1}"),
                    "scheduled_at": post_dt.isoformat(),
                    "content": post,
                    "status": "scheduled",
                })
                day_offset += cadence_days

        schedule.sort(key=lambda x: x["scheduled_at"])

        return AgentOutput(
            status="success",
            output={
                "schedule": schedule,
                "total_posts": len(schedule),
                "date_range": {
                    "start": schedule[0]["scheduled_at"] if schedule else None,
                    "end": schedule[-1]["scheduled_at"] if schedule else None,
                },
            },
            next_action=None,
            confidence=0.95,
        )
