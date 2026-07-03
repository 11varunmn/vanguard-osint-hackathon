from sqlalchemy import select

from core.database import AsyncSessionLocal
from models.models import (
    Case,
    Source,
    Artifact,
    Subject,
)


async def get_case_graph(case_id: str):

    async with AsyncSessionLocal() as db:

        nodes = []
        edges = []


        # Case node
        result = await db.execute(
            select(Case).where(Case.id == case_id)
        )

        case = result.scalar_one_or_none()


        if case:

            nodes.append({
                "id": str(case.id),
                "label": case.case_number,
                "type": "case",
                "risk": "HIGH"
            })



        # Subjects
        result = await db.execute(
            select(Subject).where(
                Subject.case_id == case_id
            )
        )

        subjects = result.scalars().all()


        for s in subjects:

            nodes.append({
                "id": str(s.id),
                "label": s.display_name,
                "type": "subject",
                "risk": str(s.risk_level.value)
            })


            edges.append({
                "source": str(case_id),
                "target": str(s.id),
                "label": "HAS_SUBJECT"
            })




        # Sources
        result = await db.execute(
            select(Source).where(
                Source.case_id == case_id
            )
        )

        sources = result.scalars().all()


        for src in sources:

            nodes.append({
                "id": str(src.id),
                "label": src.handle,
                "type": "source",
                "risk": str(src.risk_level.value)
            })


            edges.append({
                "source": str(case_id),
                "target": str(src.id),
                "label": src.platform
            })




        # Artifacts
        result = await db.execute(
            select(Artifact).where(
                Artifact.case_id == case_id
            )
        )

        artifacts = result.scalars().all()


        for a in artifacts:

            nodes.append({
                "id": str(a.id),
                "label": a.filename,
                "type": "artifact",
                "risk": "LOW"
            })


            edges.append({
                "source": str(case_id),
                "target": str(a.id),
                "label": "EVIDENCE"
            })



        return {
            "nodes": nodes,
            "edges": edges
        }





async def find_clusters(case_id:str):

    return [
        {
            "cluster": "Identity Cluster",
            "nodes": 3,
            "confidence": 0.87
        }
    ]




async def find_bridge_nodes(case_id:str):

    return [
        {
            "node": "@anon_x7",
            "importance": "HIGH"
        }
    ]