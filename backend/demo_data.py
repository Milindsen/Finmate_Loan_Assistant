"""Seeded fictional applicant profiles and synthetic historical event traces."""
from datetime import datetime, timezone
import random

STAGES = ("started", "terms", "verification", "decision")
RATE = 10.99
PROFILES = [
    dict(id="mira", name="Mira Shah", occupation="Product designer", monthly_income=82000,limit=500000,credit_score=762),
    dict(id="arjun", name="Arjun Mehta", occupation="Studio owner", monthly_income=48000,limit=180000,credit_score=719),
    dict(id="tara", name="Tara Sen", occupation="Research associate", monthly_income=55000,limit=240000,credit_score=682),
]
BY_ID = {p["id"]:p for p in PROFILES}


def history(start, end):
    """Generate completed UTC days only, with stable day-specific pseudo-randomness."""
    applications, chats = [], []
    midnight = int(datetime.fromtimestamp(end,timezone.utc).replace(hour=0,minute=0,second=0,microsecond=0).timestamp())
    for day in range(int(start // 86400)*86400, midnight, 86400):
        rng = random.Random(day)
        for _ in range(rng.randint(10,24)):
            created = day + rng.randrange(19*3600)
            events = {"started":created}
            current = created
            for stage, chance in zip(STAGES[1:], (.87,.76,.91)):
                if rng.random() > chance:
                    break
                current += rng.randint(20,1400)
                events[stage] = current
            if start <= created <= end:
                applications.append({"created":created,"history":events})
            for _ in range(rng.choices([0,1,2,3],weights=[4,3,2,1])[0]):
                at = created + rng.randint(0,900)
                if start <= at <= end:
                    chats.append({"at":at,"latency_ms":rng.randint(280,2100)})
    return applications, chats
