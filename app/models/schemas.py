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
    design_score: int = Field(..., ge=0, le=10, description="Copy structure and messaging design quality")
    animation_potential: int = Field(..., ge=0, le=10, description="Suitability for video/animated ad campaigns")
    animation_notes: str = Field(..., description="How to adapt this messaging into motion/video creatives")


class ImageAnalysisRequest(BaseModel):
    image_base64: str = Field(..., description="Base64-encoded image data")
    mime_type: str = Field(default="image/jpeg", description="Image MIME type")


class ImageAnalysisResponse(BaseModel):
    description: str
    marketing_insights: list[str]
    design_score: int = Field(..., ge=0, le=10, description="Visual design and layout quality")
    visual_style_assessment: str
    animation_potential: int = Field(..., ge=0, le=10, description="Potential for motion/video/reels adaptation")
    animation_notes: str = Field(..., description="Specific animation or motion ideas for competitive creatives")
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


class ParseDemoBatchResponse(BaseModel):
    results: list[ParseDemoResponse]
    total: int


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
