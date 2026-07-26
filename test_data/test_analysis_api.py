"""Manual API tests for analyze_text and analyze_image."""

import json
import sys
from pathlib import Path

import httpx

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8000"
ROOT = Path(__file__).resolve().parent.parent


def test_analyze_text() -> None:
    text = (ROOT / "test_data" / "competitor_ad.txt").read_text(encoding="utf-8")
    response = httpx.post(f"{BASE}/analyze_text", json={"text": text}, timeout=120.0)
    response.raise_for_status()
    data = response.json()
    print("=== /analyze_text ===")
    print(json.dumps(data, ensure_ascii=False, indent=2))
    assert "design_score" in data
    assert "animation_potential" in data
    assert "animation_notes" in data
    assert 0 <= data["design_score"] <= 10
    assert 0 <= data["animation_potential"] <= 10


def test_analyze_image() -> None:
    image_path = ROOT / "test_data" / "competitor_banner.png"
    with httpx.Client(timeout=120.0) as client:
        response = client.post(
            f"{BASE}/analyze_image",
            files={"file": (image_path.name, image_path.read_bytes(), "image/png")},
        )
    response.raise_for_status()
    data = response.json()
    print("\n=== /analyze_image ===")
    print(json.dumps(data, ensure_ascii=False, indent=2))
    assert "design_score" in data
    assert "animation_potential" in data
    assert "animation_notes" in data
    assert 0 <= data["design_score"] <= 10
    assert 0 <= data["animation_potential"] <= 10


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    try:
        test_analyze_text()
        test_analyze_image()
        print("\nOK: both endpoints returned new fields")
    except Exception as exc:
        print(f"FAILED: {exc}", file=sys.stderr)
        sys.exit(1)
