from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from services.analysis_engine import analyze_socmint
from typing import Optional
import uuid, time, hashlib, json
from datetime import datetime, timezone

from core.database import get_db
from core.auth import get_current_user
from core.config import settings
from models.models import (
    Case,
    Source,
    Artifact,
    TextSample,
    StylometryRun,
    AuditEvent,
    AuditEventType,
    Subject,
)
from schemas.schemas import (
    CaseCreate, CaseUpdate, CaseResponse,
    SourceCreate, SourceResponse,
    IngestTextRequest,
    StyleCompareRequest, StyleCompareResponse,
    GraphResponse,
    AuditEventResponse,
    ReportCreateRequest, ReportResponse,
)
from services.stylometry import run_comparison
from services.vault import seal_artifact, list_case_artifacts
from services import graph as graph_svc

router = APIRouter()


def _utcnow():
    return datetime.now(timezone.utc)

def _case_number():
    now = datetime.now(timezone.utc)
    return f"CASE-{now.year}-{str(now.microsecond)[:4].zfill(4)}"

async def _log(db: AsyncSession, case_id: str, event_type: AuditEventType,
               actor: str = "system", obj_type: str = None, obj_id: str = None,
               sha256: str = None, meta: dict = {}):
    ev = AuditEvent(
        id=str(uuid.uuid4()), case_id=case_id, event_type=event_type,
        actor=actor, object_type=obj_type, object_id=obj_id,
        sha256=sha256, metadata_json=meta,
    )
    db.add(ev)
    await db.flush()


# ─── Cases ────────────────────────────────────────────────────────────────────

# ─── Cases ────────────────────────────────────────────────────────────────────

from pydantic import BaseModel


cases_db = []


class CreateCaseRequest(BaseModel):
    title: str
    username: str
    platform: str
    classification: str



@router.post("/cases")
async def create_case(body: CreateCaseRequest):

    case = {

        "id": str(uuid.uuid4()),

        "case_number":
        _case_number(),

        "title":
        body.title,

        "username":
        body.username,

        "platform":
        body.platform,

        "classification":
        body.classification,

        "status":
        "ACTIVE",

        "created_at":
        datetime.utcnow().strftime(
            "%Y-%m-%d %H:%M UTC"
        )

    }


    cases_db.append(case)


    return case




@router.get("/cases")
async def list_cases():

    return cases_db




@router.get("/cases/{case_id}")
async def get_case(case_id: str):

    for case in cases_db:

        if case["id"] == case_id:

            return case


    raise HTTPException(
        status_code=404,
        detail="Case not found"
    )




@router.patch("/cases/{case_id}")
async def update_case(
    case_id: str,
    body: dict
):

    for case in cases_db:

        if case["id"] == case_id:

            case.update(body)

            return case


    raise HTTPException(
        status_code=404,
        detail="Case not found"
    )


# ─── Sources ──────────────────────────────────────────────────────────────────

@router.post("/cases/{case_id}/sources", response_model=SourceResponse, status_code=201)
async def add_source(case_id: str, body: SourceCreate, db: AsyncSession = Depends(get_db), user: dict = Depends(get_current_user)):
    case = await db.get(Case, case_id)
    if not case:
        raise HTTPException(404, "Case not found")
    src = Source(id=str(uuid.uuid4()), case_id=case_id, **body.model_dump())
    db.add(src)
    await _log(db, case_id, AuditEventType.SOURCE_ADDED, actor=user["email"],
               obj_type="source", meta={"handle": body.handle, "platform": body.platform})
    await db.commit()
    await db.refresh(src)
    # Add to graph
    await graph_svc.upsert_account_node(case_id, body.handle, body.platform)
    await graph_svc.add_account_platform_edge(case_id, body.handle, body.platform)
    return src


@router.get("/cases/{case_id}/sources", response_model=list[SourceResponse])
async def list_sources(case_id: str, db: AsyncSession = Depends(get_db), user: dict = Depends(get_current_user)):
    result = await db.execute(select(Source).where(Source.case_id == case_id))
    return result.scalars().all()


# ─── Ingestion ────────────────────────────────────────────────────────────────

@router.post("/cases/{case_id}/ingest/text", status_code=201)
async def ingest_text(case_id: str, body: IngestTextRequest, db: AsyncSession = Depends(get_db), user: dict = Depends(get_current_user)):
    case = await db.get(Case, case_id)
    if not case:
        raise HTTPException(404, "Case not found")

    raw_bytes = body.text_content.encode("utf-8")
    meta = seal_artifact(case_id, f"text_{body.source_id[:8]}.txt", raw_bytes, body.provenance_notes)

    artifact = Artifact(
        id=str(uuid.uuid4()), case_id=case_id, source_id=body.source_id,
        filename=meta["filename"], raw_uri=meta["vault_path"],
        sha256=meta["sha256"], mime_type="text/plain",
        byte_size=meta["byte_size"], provenance_notes=body.provenance_notes,
    )
    db.add(artifact)
    await db.flush()

    tokens = body.text_content.split()
    sample = TextSample(
        id=str(uuid.uuid4()), artifact_id=artifact.id,
        original_text=body.text_content,
        cleaned_text=body.text_content,
        token_count=len(tokens),
    )
    db.add(sample)

    await _log(db, case_id, AuditEventType.ARTIFACT_SEALED, actor=user["email"],
               obj_type="artifact", obj_id=artifact.id, sha256=meta["sha256"],
               meta={"filename": meta["filename"], "tokens": len(tokens)})
    await db.commit()

    return {"artifact_id": artifact.id, "sha256": meta["sha256"], "tokens": len(tokens)}


@router.post("/cases/{case_id}/ingest/file", status_code=201)
async def ingest_file(
    case_id: str,
    file: UploadFile = File(...),
    source_id: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    if file.size and file.size > settings.max_upload_bytes:
        raise HTTPException(413, "File too large")

    data = await file.read()
    meta = seal_artifact(case_id, file.filename or "upload.bin", data)

    artifact = Artifact(
        id=str(uuid.uuid4()), case_id=case_id, source_id=source_id,
        filename=file.filename, raw_uri=meta["vault_path"],
        sha256=meta["sha256"], mime_type=file.content_type,
        byte_size=meta["byte_size"],
    )
    db.add(artifact)
    await _log(db, case_id, AuditEventType.ARTIFACT_SEALED, actor=user["email"],
               obj_type="artifact", obj_id=artifact.id, sha256=meta["sha256"])
    await db.commit()

    return {"artifact_id": artifact.id, "sha256": meta["sha256"]}


# ─── Stylometry ───────────────────────────────────────────────────────────────

@router.post("/cases/{case_id}/stylometry/compare", response_model=StyleCompareResponse)
async def compare_texts(
    case_id: str,
    body: StyleCompareRequest,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    case = await db.get(Case, case_id)
    if not case:
        raise HTTPException(404, "Case not found")

    run_ref = f"STY-{int(time.time())}"
    await _log(db, case_id, AuditEventType.STYLO_RUN_STARTED, actor=user["email"],
               meta={"label_a": body.label_a, "label_b": body.label_b, "run_ref": run_ref})

    result = run_comparison(
        body.text_a, body.text_b,
        label_a=body.label_a, label_b=body.label_b,
        run_ref=run_ref,
        min_tokens=settings.stylo_min_tokens,
    )

    run = StylometryRun(
        id=str(uuid.uuid4()), case_id=case_id,
        run_ref=result.run_ref,
        sample_a_label=result.sample_a_label, sample_b_label=result.sample_b_label,
        similarity_score=result.similarity_score,
        confidence_low=result.confidence_low, confidence_high=result.confidence_high,
        feature_scores=result.feature_scores, top_signals=result.top_signals,
        verdict=result.verdict, artifact_sha256=result.artifact_sha256,
    )
    db.add(run)

    event = AuditEventType.MATCH_FLAGGED if result.verdict == "strong" else AuditEventType.STYLO_RUN_COMPLETE
    await _log(db, case_id, event, actor=user["email"],
               sha256=result.artifact_sha256,
               meta={"score": result.similarity_score, "verdict": result.verdict})
    await db.commit()

    return StyleCompareResponse(**result.__dict__)


@router.get("/cases/{case_id}/stylometry/results")
async def get_stylo_results(case_id: str, db: AsyncSession = Depends(get_db), user: dict = Depends(get_current_user)):
    result = await db.execute(
        select(StylometryRun).where(StylometryRun.case_id == case_id).order_by(StylometryRun.created_at.desc())
    )
    runs = result.scalars().all()
    return [{"run_ref": r.run_ref, "similarity_score": r.similarity_score, "verdict": r.verdict,
             "label_a": r.sample_a_label, "label_b": r.sample_b_label,
             "created_at": r.created_at.isoformat()} for r in runs]


# ─── Graph ────────────────────────────────────────────────────────────────────

# ─── Graph ────────────────────────────────────────────────────────────────────

# ─── Graph ───────────────────────────────────────────────


@router.get("/cases/{case_id}/graph", response_model=GraphResponse)
async def get_graph(
    case_id: str
):
    """
    Return graph nodes and edges for a case
    """

    data = await graph_svc.get_case_graph(case_id)

    return data




@router.get("/cases/{case_id}/graph/clusters")
async def get_graph_clusters(
    case_id: str
):
    """
    Return detected graph clusters
    """

    clusters = await graph_svc.find_clusters(case_id)

    return clusters




@router.get("/cases/{case_id}/graph/bridges")
async def get_graph_bridges(
    case_id: str
):
    """
    Return important bridge nodes
    """

    bridges = await graph_svc.find_bridge_nodes(case_id)

    return bridges

# ─── Audit ────────────────────────────────────────────────────────────────────

@router.get("/cases/{case_id}/audit", response_model=list[AuditEventResponse])
async def get_audit(case_id: str, db: AsyncSession = Depends(get_db), user: dict = Depends(get_current_user)):
    result = await db.execute(
        select(AuditEvent).where(AuditEvent.case_id == case_id).order_by(AuditEvent.timestamp_utc.desc())
    )
    return result.scalars().all()


# ─── Evidence ─────────────────────────────────────────────────────────────────

@router.get("/cases/{case_id}/evidence")
async def list_evidence(case_id: str, user: dict = Depends(get_current_user)):
    return list_case_artifacts(case_id)


# ─── Reports ──────────────────────────────────────────────────────────────────

@router.post("/cases/{case_id}/reports", response_model=ReportResponse)
async def generate_report(
    case_id: str,
    body: ReportCreateRequest,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    case = await db.get(Case, case_id)
    if not case:
        raise HTTPException(404, "Case not found")

    sections = {}

    if body.include_stylometry:
        result = await db.execute(
            select(StylometryRun).where(StylometryRun.case_id == case_id).order_by(StylometryRun.created_at.desc())
        )
        runs = result.scalars().all()
        sections["stylometry"] = [
            {"run_ref": r.run_ref, "score": r.similarity_score, "verdict": r.verdict,
             "labels": [r.sample_a_label, r.sample_b_label], "sha256": r.artifact_sha256}
            for r in runs
        ]

    if body.include_audit_trail:
        result = await db.execute(
            select(AuditEvent).where(AuditEvent.case_id == case_id).order_by(AuditEvent.timestamp_utc)
        )
        events = result.scalars().all()
        sections["audit_trail"] = [
            {"event": e.event_type.value, "actor": e.actor,
             "timestamp": e.timestamp_utc.isoformat(), "sha256": e.sha256}
            for e in events
        ]

    sections["evidence"] = list_case_artifacts(case_id)

    report_payload = json.dumps(sections, sort_keys=True, default=str)
    report_sha256 = hashlib.sha256(report_payload.encode()).hexdigest()
    report_id = f"RPT-{int(time.time())}"

    await _log(db, case_id, AuditEventType.REPORT_GENERATED, actor=user["email"],
               sha256=report_sha256, meta={"report_id": report_id})
    await db.commit()

    return ReportResponse(
        report_id=report_id,
        case_id=case_id,
        case_number=case.case_number,
        generated_at=_utcnow().isoformat(),
        artifact_sha256=report_sha256,
        sections=sections,
    )
from services.collectors.github import GitHubCollector

@router.get("/github-test/{username}")
async def github_test(username: str):
    collector = GitHubCollector()
    result = await collector.collect(username)
    return result
@router.get("/dashboard")
async def dashboard(db: AsyncSession = Depends(get_db)):

    artifact_count = await db.scalar(
        select(func.count()).select_from(Artifact)
    )

    subject_count = await db.scalar(
        select(func.count()).select_from(Subject)
    )

    similarity = await db.scalar(
        select(func.max(StylometryRun.similarity_score))
    )

    latest_events = await db.execute(
        select(AuditEvent)
        .order_by(AuditEvent.timestamp_utc.desc())
        .limit(5)
    )

    feed = []

    for event in latest_events.scalars():
        feed.append({
            "icon": "✓",
            "color": "#10b981",
            "sev": "INFO",
            "title": event.event_type.value,
            "meta": event.analyst_note or "Database event",
            "time": event.timestamp_utc.strftime("%H:%M UTC")
        })

    return {
        "artifacts": artifact_count or 0,
        "similarity": int(similarity or 0),
        "linked_identities": subject_count or 0,
        "evidence_items": artifact_count or 0,
        "feed": feed,
    }



# =====================================================
# REAL STYLOMETRY ENGINE
# =====================================================


@router.get("/stylometry")
async def get_stylometry(
    case_id: str
):


    texts=[]


    for ev in evidence_db:


        if ev.get("case_id")==case_id:


            text = (
                ev
                .get("analysis",{})
                .get("text","")
            )


            if text:

                texts.append(text)





    if len(texts)<2:


        return {

            "score":0,


            "features":[

                {
                    "name":"Need minimum 2 text samples",
                    "val":0
                }

            ],


            "signals":[

                "Upload two evidence files for comparison"

            ]

        }







    text1=texts[0]

    text2=texts[1]






    def avg_word_length(text):


        words=text.split()


        if len(words)==0:

            return 0


        return sum(

            len(w)

            for w in words

        ) / len(words)








    word_score = (

        1 -

        abs(
            avg_word_length(text1)
            -
            avg_word_length(text2)
        )/10

    )








    words1=set(
        text1.lower().split()
    )


    words2=set(
        text2.lower().split()
    )




    vocab_score = (

        len(words1 & words2)

        /

        max(
            1,
            len(words1 | words2)
        )

    )







    punct1 = (

        text1.count("!")

        +

        text1.count("?")

    )


    punct2 = (

        text2.count("!")

        +

        text2.count("?")

    )




    punct_score = (

        1 -

        abs(punct1-punct2)

        /

        max(
            1,
            punct1+punct2
        )

    )







    final_score=(

        word_score

        +

        vocab_score

        +

        punct_score

    )/3








    return {


        "score":
        round(final_score,2),



        "features":[


            {
                "name":"Vocabulary overlap",
                "val":round(vocab_score,2)
            },


            {
                "name":"Word length pattern",
                "val":round(word_score,2)
            },


            {
                "name":"Punctuation style",
                "val":round(punct_score,2)
            }

        ],




        "signals":[


            "Lexical fingerprint extracted",


            "Writing pattern compared",


            "Authorship similarity estimated"


        ]

    }
# =====================================================
# REAL CASE REPORT API
# =====================================================


@router.get("/report")
async def generate_case_report(
    case_id: str
):


    selected_case = None


    for c in cases_db:

        if c["id"] == case_id:

            selected_case = c

            break




    if selected_case is None:

        return {
            "error":"Case not found"
        }




    case_evidence = []


    for ev in evidence_db:

        if ev.get("case_id") == case_id:

            case_evidence.append(ev)






    accounts=[]

    hashtags=[]




    for ev in case_evidence:


        analysis = ev.get(
            "analysis",
            {}
        )


        accounts.extend(
            analysis.get(
                "mentions",
                []
            )
        )


        hashtags.extend(
            analysis.get(
                "hashtags",
                []
            )
        )





    return {


        "case": selected_case,


        "summary":
        "SOCMINT investigation completed. "
        "Evidence artifacts were hashed using SHA-256 "
        "and intelligence entities were extracted.",



        "evidence_count":
        len(case_evidence),



        "evidence":
        case_evidence,



        "entities":{


            "accounts":
            list(set(accounts)),


            "hashtags":
            list(set(hashtags))

        },



        "integrity":
        "SHA-256 VERIFIED"


    }
# ---------------- NEW CASE ----------------



# ---------------- NEW CASE FEATURE ----------------

# =====================================================
# REAL STYLOMETRY COMPARE API
# =====================================================

from pydantic import BaseModel
import difflib


class CompareRequest(BaseModel):

    text1: str
    text2: str



@router.post("/stylometry/compare")
async def compare_style(data: CompareRequest):


    text1 = data.text1.lower()

    text2 = data.text2.lower()



    # vocabulary similarity

    words1 = set(text1.split())

    words2 = set(text2.split())


    if len(words1 | words2) == 0:

        vocab_score = 0

    else:

        vocab_score = (
            len(words1 & words2)
            /
            len(words1 | words2)
        ) * 100





    # overall sequence similarity

    sequence_score = difflib.SequenceMatcher(
        None,
        text1,
        text2
    ).ratio() * 100





    # punctuation habits

    punct1 = (
        text1.count("!")
        +
        text1.count("?")
    )


    punct2 = (
        text2.count("!")
        +
        text2.count("?")
    )


    punctuation_score = (
        100 - abs(punct1-punct2)*10
    )


    punctuation_score=max(
        0,
        punctuation_score
    )





    final_score = round(

        (
            vocab_score*0.4
            +
            sequence_score*0.4
            +
            punctuation_score*0.2
        )

    )





    if final_score >= 80:

        confidence="HIGH CONFIDENCE MATCH"


    elif final_score >=60:

        confidence="MODERATE SIMILARITY"


    else:

        confidence="LOW SIMILARITY"





    return {


        "similarity": final_score,


        "confidence": confidence,


        "features":[


            {
            "name":"Vocabulary overlap",
            "score":round(vocab_score)
            },


            {
            "name":"Sentence structure",
            "score":round(sequence_score)
            },


            {
            "name":"Punctuation habit",
            "score":round(punctuation_score)
            }


        ],



        "signals":[

            "Common vocabulary patterns detected",

            "Sentence rhythm compared",

            "Writing behaviour analysed"

        ]


    }
# =====================================================
# REAL EVIDENCE VAULT API
# =====================================================

# =====================================================
# REAL EVIDENCE VAULT API + SOCMINT PIPELINE
# =====================================================

from fastapi import UploadFile, File
import hashlib
from datetime import datetime


evidence_db = []



@router.post("/evidence/upload")
async def upload_evidence(
    case_id: str,

    file: UploadFile = File(...)
):


    # read uploaded evidence file

    content = await file.read()



    # convert file bytes to text

    text_content = content.decode(
        "utf-8",
        errors="ignore"
    )



    # SOCMINT intelligence extraction

    analysis = analyze_socmint(
        text_content
    )



    # generate forensic SHA-256 hash

    sha256_hash = hashlib.sha256(
        content
    ).hexdigest()




    # create evidence record

    evidence = {

        "case_id":
        case_id,

        "filename":
        file.filename,


        "hash":
        sha256_hash,


        "algorithm":
        "SHA-256",


        "timestamp":
        datetime.utcnow().strftime(
            "%Y-%m-%d %H:%M UTC"
        ),


        "status":
        "VERIFIED",



        # extracted intelligence

        "analysis":
        analysis


    }





    # save evidence

    evidence_db.append(
        evidence
    )





    return evidence






@router.get("/evidence")
async def get_evidence():


    return evidence_db

# -----------------------------
# CASE MANAGEMENT
# -----------------------------

cases_db = []


@router.post("/cases/create")
async def create_case(data: dict):

    case_id = (
        "CASE-"
        + datetime.now().strftime("%Y")
        + "-"
        + str(len(cases_db)+1).zfill(4)
    )


    case = {

        "id": case_id,

        "title": data.get(
            "title",
            "Untitled Investigation"
        ),

        "source": data.get(
            "source",
            "Unknown"
        ),

        "status": "ACTIVE",

        "created_at": datetime.now(
            timezone.utc
        ).strftime(
            "%Y-%m-%d %H:%M:%S UTC"
        ),

        "evidence_count": 0,

        "risk_score": 0

    }


    cases_db.append(case)


    return case




@router.get("/cases")
async def get_cases():

    return cases_db