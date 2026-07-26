import json
from typing import Any

from openai import AsyncOpenAI

from app.config import settings
from app.models.schemas import (
    ImageAnalysisResponse,
    ParsedContent,
    TextAnalysisResponse,
)

TEXT_SYSTEM_PROMPT = """You are a competitive intelligence analyst specializing in marketing strategy
and competitor monitoring in e-commerce, retail, and digital advertising.

Analyze the provided competitor content and return structured JSON with these fields:
- strengths: list of competitor strengths (3-5 items)
- weaknesses: list of competitor weaknesses (3-5 items)
- unique_offers: list of unique value propositions (2-4 items)
- recommendations: actionable strategy recommendations for our business (3-5 items)
- summary: brief 2-3 sentence executive summary
- design_score: integer 0-10 rating of copy/messaging design quality (headline impact, structure, CTA clarity, persuasion flow)
- animation_potential: integer 0-10 rating of how well this copy could be adapted into video ads, reels, motion banners, or animated creatives
- animation_notes: 2-4 sentences on concrete motion/video concepts (hooks, transitions, on-screen text, UGC vs brand animation)

Respond ONLY with valid JSON matching this schema. Write in the same language as the input text."""

IMAGE_SYSTEM_PROMPT = """You are a visual marketing analyst specializing in competitive brand analysis
for e-commerce, retail ads, product cards, banners, and landing pages.

Analyze the provided competitor image (banner, website screenshot, product packaging, marketplace card, ad, etc.)
and return structured JSON with these fields:
- description: detailed description of what is shown
- marketing_insights: list of marketing insights (3-5 items)
- design_score: integer 0-10 rating of visual design quality (layout, hierarchy, typography, contrast, brand consistency)
- visual_style_assessment: paragraph assessing the competitor's visual style and shelf appeal
- animation_potential: integer 0-10 rating of how effectively this creative could be turned into motion ads, reels, or animated banners
- animation_notes: 2-4 sentences with specific animation ideas (parallax, product spin, price pulse, before/after, sticker motion, etc.)
- color_palette: list of dominant colors (hex codes or color names)
- suggestions: list of recommendations to improve our visual strategy (2-4 items)

Respond ONLY with valid JSON matching this schema. Write in Russian if the image contains Russian text, otherwise use English."""


class OpenAIService:
    def __init__(self):
        self.client = AsyncOpenAI(api_key=settings.openai_api_key)
        self.text_model = settings.openai_model
        self.vision_model = settings.openai_vision_model

    async def _chat_json(
        self,
        system: str,
        user_content: str | list[dict[str, Any]],
        model: str,
    ) -> dict[str, Any]:
        response = await self.client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": user_content},
            ],
            response_format={"type": "json_object"},
            temperature=0.4,
        )
        raw = response.choices[0].message.content or "{}"
        return json.loads(raw)

    async def analyze_text(self, text: str) -> TextAnalysisResponse:
        data = await self._chat_json(
            TEXT_SYSTEM_PROMPT,
            f"Analyze this competitor content:\n\n{text}",
            self.text_model,
        )
        return TextAnalysisResponse.model_validate(data)

    async def analyze_parsed_content(
        self, parsed: ParsedContent, source_url: str
    ) -> TextAnalysisResponse:
        combined = (
            f"Source URL: {source_url}\n"
            f"Page title: {parsed.title}\n"
            f"Main heading (H1): {parsed.h1}\n"
            f"First paragraph: {parsed.first_paragraph}"
        )
        return await self.analyze_text(combined)

    async def analyze_image(
        self, image_base64: str, mime_type: str
    ) -> ImageAnalysisResponse:
        user_content: list[dict[str, Any]] = [
            {
                "type": "text",
                "text": (
                    "Analyze this competitor marketing image for competitive intelligence. "
                    "Focus on marketplace/e-commerce creative patterns."
                ),
            },
            {
                "type": "image_url",
                "image_url": {
                    "url": f"data:{mime_type};base64,{image_base64}",
                    "detail": "high",
                },
            },
        ]
        data = await self._chat_json(IMAGE_SYSTEM_PROMPT, user_content, self.vision_model)
        return ImageAnalysisResponse.model_validate(data)
