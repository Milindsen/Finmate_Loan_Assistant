"""Cohort metrics use applications started in the selected UTC calendar days."""
from collections import Counter
from datetime import datetime, timezone
from statistics import mean, median
from demo_data import STAGES, history


def ratio(n,d):
    return round(100*n/d,1) if d else None


def metrics(apps, chats, days, start, end):
    stage_counts = Counter()
    stage_times = {s:[] for s in STAGES[1:]}
    daily = Counter()
    durations = []
    abandoned = 0
    for app in apps:
        events = app["history"]
        daily[datetime.fromtimestamp(app["created"],timezone.utc).date().isoformat()] += 1
        last = events["started"]
        for index,stage in enumerate(STAGES):
            stamp = events.get(stage)
            if stamp is None or stamp < last or stamp > end:
                break
            if index:
                stage_times[stage].append((stamp-last)/60)
            last = stamp
            stage_counts[stage] += 1
        if "decision" in events and events["decision"] <= end:
            durations.append((events["decision"]-events["started"])/60)
        elif end-last >= 86400:
            abandoned += 1
    funnel = []
    for i,stage in enumerate(STAGES):
        reached = stage_counts[stage]
        previous = stage_counts[STAGES[max(0,i-1)]]
        funnel.append(dict(stage=stage,count=reached,conversion=ratio(reached,previous),
                           dropoff=previous-reached,dropoff_rate=ratio(previous-reached,previous),
                           median_minutes=round(median(stage_times[stage]),2) if stage_times.get(stage) else None))
    total = len(apps)
    points = []
    for i in range(days):
        day = datetime.fromtimestamp(start+86400*i,timezone.utc).date().isoformat()
        points.append({"date":day,"count":daily[day]})
    worst = max(funnel[1:],key=lambda row:row["dropoff"])
    insights = []
    if total:
        insights.append(f"{len(durations)} of {total} applications reached a decision ({ratio(len(durations),total)}%).")
        if worst["dropoff"]:
            insights.append(f"The largest stage loss occurred before {worst['stage']}: {worst['dropoff']} applications. Inspect that handoff.")
        insights.append(f"{abandoned} incomplete applications had no stage activity for at least 24 hours.")
    if chats:
        insights.append(f"Mean assistant response time was {round(mean(c['latency_ms'] for c in chats))} ms across {len(chats)} messages.")
    return dict(days=days,applications=total,completed=len(durations),abandoned=abandoned,
                completion_rate=ratio(len(durations),total),abandonment_rate=ratio(abandoned,total),
                median_processing_minutes=round(median(durations),2) if durations else None,
                chat_messages=len(chats),avg_latency_ms=round(mean(c["latency_ms"] for c in chats)) if chats else None,
                funnel=funnel,daily=points,insights=insights)


def report(store, days, now):
    midnight = datetime.fromtimestamp(now,timezone.utc).replace(hour=0,minute=0,second=0,microsecond=0).timestamp()
    start = midnight - 86400*(days-1)
    seeded, simulated_chats = history(start,now)
    apps, chats = store.window(start,now)
    data = metrics(seeded+apps, simulated_chats+chats, days,start,now)
    modes = Counter(c["mode"] for c in chats)
    data.update(synthetic=True, seeded_applications=len(seeded), interactive_applications=len(apps),
                seeded_chats=len(simulated_chats), interactive_chats=len(chats),
                interactive_gemini_messages=modes["gemini"], interactive_local_messages=modes["local"])
    return data
