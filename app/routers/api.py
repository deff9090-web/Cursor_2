from fastapi import APIRouter, File, HTTPException, UploadFile

from app.models.schemas import (
    HistoryResponse,
    ImageAnalysisResponse,
    ParseDemoRequest,
    ParseDemoResponse,
    TextAnalysisRequest,
    TextAnalysisResponse,
)
from app.services.history_service import HistoryService
from app.services.openai_service import OpenAIService
from app.services.parser_service import ParserService

router = APIRouter()
history_service = HistoryService()
openai_service = OpenAIService()
parser_service = ParserService()


def _ensure_api_key() -> None:
    from app.config import settings

    if not settings.openai_api_key:
        raise HTTPException(
            status_code=503,
            detail="OPENAI_API_KEY is not configured. Copy .env.example to .env and set your key.",
        )


@router.post("/analyze_text", response_model=TextAnalysisResponse)
async def analyze_text(body: TextAnalysisRequest) -> TextAnalysisResponse:
    _ensure_api_key()
    try:
        result = await openai_service.analyze_text(body.text)
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"OpenAI API error: {exc}") from exc

    history_service.add(
        entry_type="text",
        input_preview=body.text,
        result_summary=result.summary,
        full_result=result.model_dump(),
    )
    return result


@router.post("/analyze_image", response_model=ImageAnalysisResponse)
async def analyze_image(
    file: UploadFile = File(...),
) -> ImageAnalysisResponse:
    _ensure_api_key()

    if not file.content_type or not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="File must be an image (JPEG, PNG, WebP, GIF)")

    image_bytes = await file.read()
    if len(image_bytes) > 10 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="Image size must not exceed 10 MB")

    import base64

    image_base64 = base64.b64encode(image_bytes).decode("utf-8")

    try:
        result = await openai_service.analyze_image(image_base64, file.content_type)
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"OpenAI API error: {exc}") from exc

    history_service.add(
        entry_type="image",
        input_preview=file.filename or "uploaded_image",
        result_summary=result.description[:300],
        full_result=result.model_dump(),
    )
    return result


@router.post("/analyze_image_json", response_model=ImageAnalysisResponse)
async def analyze_image_json(body: dict) -> ImageAnalysisResponse:
    """Alternative JSON endpoint for base64 image data."""
    from app.models.schemas import ImageAnalysisRequest

    _ensure_api_key()
    req = ImageAnalysisRequest.model_validate(body)
    try:
        result = await openai_service.analyze_image(req.image_base64, req.mime_type)
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"OpenAI API error: {exc}") from exc

    history_service.add(
        entry_type="image",
        input_preview="base64_image",
        result_summary=result.description[:300],
        full_result=result.model_dump(),
    )
    return result


@router.post("/parse_demo", response_model=ParseDemoResponse)
async def parse_demo(body: ParseDemoRequest) -> ParseDemoResponse:
    _ensure_api_key()
    url_str = str(body.url)

    try:
        parsed = await parser_service.fetch_and_parse(url_str)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Failed to fetch URL: {exc}") from exc

    try:
        analysis = await openai_service.analyze_parsed_content(parsed, url_str)
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"OpenAI API error: {exc}") from exc

    result = ParseDemoResponse(url=url_str, parsed=parsed, analysis=analysis)

    history_service.add(
        entry_type="parse",
        input_preview=url_str,
        result_summary=analysis.summary,
        full_result=result.model_dump(),
    )
    return result


@router.get("/history", response_model=HistoryResponse)
async def get_history() -> HistoryResponse:
    entries = history_service.get_all()
    return HistoryResponse(entries=entries, total=len(entries))
