import asyncio
from sqlalchemy import delete

from core.database import AsyncSessionLocal
from models.models import (
    User,
    Case,
    Source,
    Artifact,
    Subject,
    StylometryRun,
    AuditEvent,
    RiskLevel,
    CaseStatus,
    AuditEventType,
)


async def seed():
    async with AsyncSessionLocal() as db:
        # Clear old data
        await db.execute(delete(AuditEvent))
        await db.execute(delete(StylometryRun))
        await db.execute(delete(Artifact))
        await db.execute(delete(Source))
        await db.execute(delete(Subject))
        await db.execute(delete(Case))
        await db.execute(delete(User))

        user = User(
            email="admin@vanguard.local",
            hashed_password="demo",
            display_name="Administrator",
            role="admin",
        )
        db.add(user)
        await db.flush()

        case = Case(
            case_number="CASE-2024-0047",
            title="Dark Web Investigation",
            description="Demo investigation",
            classification="RESTRICTED",
            status=CaseStatus.OPEN,
            owner_id=user.id,
        )
        db.add(case)
        await db.flush()

        source = Source(
            case_id=case.id,
            platform="Twitter",
            handle="@anon_x7",
            source_url="https://twitter.com/anon_x7",
            token_count=2341,
            risk_level=RiskLevel.HIGH,
        )
        db.add(source)
        await db.flush()

        artifact = Artifact(
            case_id=case.id,
            source_id=source.id,
            filename="anon_x7_posts_001.json",
            sha256="a3f8c2d1eb5f6ab7c890123456789abcdef123456789abcdef123456789abcd",
            mime_type="application/json",
            byte_size=24576,
        )
        db.add(artifact)

        subject = Subject(
            case_id=case.id,
            display_name="@anon_x7",
            platforms=["Twitter", "Reddit"],
            aliases=["anon_x7"],
            risk_level=RiskLevel.HIGH,
            notes="Primary subject of investigation",
        )
        db.add(subject)

        run = StylometryRun(
            case_id=case.id,
            run_ref="STYLO-0047",
            sample_a_label="@anon_x7",
            sample_b_label="darkbyte_99",
            similarity_score=87.0,
            confidence_low=84.0,
            confidence_high=90.0,
            verdict="HIGH_CONFIDENCE_MATCH",
            top_signals=[
                "Lexical density",
                "Punctuation pattern",
                "Sentence rhythm",
            ],
        )
        db.add(run)

        event = AuditEvent(
            case_id=case.id,
            event_type=AuditEventType.MATCH_FLAGGED,
            actor="system",
            object_type="StylometryRun",
            object_id=run.id,
            sha256=artifact.sha256,
            analyst_note="High confidence identity overlap detected.",
        )
        db.add(event)

        await db.commit()
        print("✅ Demo data inserted successfully!")


if __name__ == "__main__":
    asyncio.run(seed())