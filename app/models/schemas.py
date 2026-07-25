from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, Field, HttpUrl


class TextAnalysisRequest(BaseModel):
    text: str = Field(..., min_length=10, description="Competitor text to analyze")


class TextAnalysisResponse(BaseModel):
    strengths: list[str]
    weaknesses: list[str]
    unique_offers: list[str]
    recommendations: list[str]
    summary: str


class ImageAnalysisRequest(BaseModel):
    image_base64: str = Field(..., description="Base64-encoded image data")
    mime_type: str = Field(default="image/jpeg", description="Image MIME type")


class ImageAnalysisResponse(BaseModel):
    description: str
    marketing_insights: list[str]
    visual_style_score: int = Field(..., ge=1, le=10)
    visual_style_assessment: str
    color_palette: list[str]
    suggestions: list[str]


class ParseDemoRequest(BaseModel):
    url: HttpUrl


class ParsedContent(BaseModel):
    title: str
    h1: str
    first_paragraph: str


class ParseDemoResponse(BaseModel):
    url: str
    parsed: ParsedContent
    analysis: TextAnalysisResponse


class HistoryEntry(BaseModel):
    id: str
    type: Literal["text", "image", "parse"]
    timestamp: datetime
    input_preview: str
    result_summary: str
    full_result: dict[str, Any]


class HistoryResponse(BaseModel):
    entries: list[HistoryEntry]
    total: int
