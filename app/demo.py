from datetime import UTC, datetime, timedelta

from sqlalchemy import select

from app.db import Base, SessionLocal, engine
from app.models import Issue, Repo


def seed_demo():
    Base.metadata.create_all(engine)
    with SessionLocal.begin() as session:
        if session.scalar(select(Repo).limit(1)):
            return
        repo = Repo(owner="sample", name="release-tracker")
        session.add(repo)
        session.flush()
        now = datetime.now(UTC)
        rows = [
            (12, "Retry fails after a dropped connection", ["bug", "networking"], 23, 0, "open"),
            (17, "Clarify the API pagination example", ["documentation", "good first issue"], 14, 0, "open"),
            (23, "Preserve filters when returning to the issue list", ["enhancement"], 3, 2, "open"),
            (31, "Expose validation details for rejected imports", ["bug", "good first issue"], 9, 0, "open"),
            (42, "Show who changed the release milestone", ["enhancement"], 33, 3, "open"),
            (48, "Update keyboard shortcuts in quick start", ["documentation"], 2, 1, "closed"),
        ]
        for number, title, labels, age, comments, state in rows:
            date = now - timedelta(days=age)
            session.add(Issue(repo_id=repo.id, number=number, title=title, author="sample-contributor",
                              labels=labels, state=state, comments_count=comments,
                              created_at=date - timedelta(days=2), updated_at=date,
                              closed_at=date if state == "closed" else None))
