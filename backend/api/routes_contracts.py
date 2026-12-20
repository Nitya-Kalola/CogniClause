from fastapi import APIRouter, File, HTTPException, Request, UploadFile, Form

from database.supabase_client import supabase
from services.clause_service import AI_RESULTS, evaluate_contract
from services.parser_service import extract_text

router = APIRouter()
MAX_CONTRACT_CHARACTERS = 200_000
AI_JOB_OWNERS: dict[str, str] = {}


def get_authenticated_user_id(request: Request) -> str:
    """Validate a Supabase access token and return its trusted user ID."""
    if not supabase:
        raise HTTPException(status_code=503, detail="Authentication service is not configured.")

    scheme, _, token = request.headers.get("authorization", "").partition(" ")
    if scheme.lower() != "bearer" or not token.strip():
        raise HTTPException(status_code=401, detail="Sign in to use contract analysis.")

    try:
        response = supabase.auth.get_user(token.strip())
        if not response.user:
            raise ValueError("No user in token response")
        return str(response.user.id)
    except Exception as exc:
        raise HTTPException(
            status_code=401,
            detail="Your session is invalid or expired. Please sign in again.",
        ) from exc


def save_contract(user_id: str, name: str, text: str, result: dict) -> None:
    if not supabase:
        return
    try:
        supabase.table("contracts").insert(
            {
                "name": name[:255],
                "text": text,
                "risk_score": result.get("average_risk_score"),
                "level": result.get("risk_level") or result.get("overall_risk"),
                "categories_summary": result.get("categories_summary"),
                "details": result.get("details"),
                "user_id": user_id,
            }
        ).execute()
    except Exception as exc:
        # The analysis can still be returned if history persistence is unavailable.
        print("Supabase contract insert failed:", type(exc).__name__)


@router.post("/evaluate")
async def evaluate(request: Request):
    user_id = get_authenticated_user_id(request)
    try:
        payload = await request.json()
    except Exception as exc:
        raise HTTPException(status_code=400, detail="Invalid JSON payload.") from exc

    text = None
    if isinstance(payload, dict):
        for key in ("text", "content", "contract_text", "body"):
            value = payload.get(key)
            if isinstance(value, dict):
                value = value.get("text")
            if value is not None:
                text = value
                break
    elif isinstance(payload, str):
        text = payload

    if not isinstance(text, str) or not text.strip():
        raise HTTPException(status_code=422, detail="Contract text is required.")
    if len(text) > MAX_CONTRACT_CHARACTERS:
        raise HTTPException(status_code=413, detail="Contract text must be 200,000 characters or fewer.")

    try:
        result = evaluate_contract(text)
    except Exception as exc:
        print("Contract evaluation failed:", type(exc).__name__)
        raise HTTPException(status_code=500, detail="Contract evaluation failed.") from exc

    job_id = result.get("job_id")
    if job_id:
        AI_JOB_OWNERS[job_id] = user_id

    name = "manual evaluation"
    if isinstance(payload, dict):
        name = payload.get("name") or payload.get("filename") or name
    save_contract(user_id, str(name), text, result)
    return result


@router.post("/upload")
async def upload_contract(
    request: Request,
    file: UploadFile = File(...),
    name: str | None = Form(None),
):
    user_id = get_authenticated_user_id(request)
    try:
        text = await extract_text(file)
    finally:
        await file.close()
    if not text.strip():
        raise HTTPException(status_code=422, detail="No readable text was found in the uploaded file.")
    if len(text) > MAX_CONTRACT_CHARACTERS:
        raise HTTPException(status_code=413, detail="Extracted contract text must be 200,000 characters or fewer.")

    try:
        result = evaluate_contract(text)
    except Exception as exc:
        print("Uploaded contract evaluation failed:", type(exc).__name__)
        raise HTTPException(status_code=500, detail="Contract evaluation failed.") from exc

    job_id = result.get("job_id")
    if job_id:
        AI_JOB_OWNERS[job_id] = user_id
    save_contract(user_id, name or file.filename or "uploaded contract", text, result)
    return result


@router.get("/ai-status/{job_id}")
async def get_ai_status(job_id: str, request: Request):
    user_id = get_authenticated_user_id(request)
    if AI_JOB_OWNERS.get(job_id) != user_id:
        raise HTTPException(status_code=404, detail="Analysis job not found.")
    result = AI_RESULTS.get(job_id, {"status": "processing"})
    if result.get("status") == "failed":
        return {"status": "failed", "message": "AI suggestions are temporarily unavailable."}
    return result
