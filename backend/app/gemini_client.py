import json
import logging
import os

from google import genai
from google.genai import types

logger = logging.getLogger(__name__)

_FOOD_ANALYSIS_PROMPT = """
이 이미지에 있는 음식을 분석해서 아래 JSON 형식으로만 응답하세요.
반드시 지켜야 할 규칙:
- food_name(음식명)은 반드시 한국어(한글)로만 작성합니다. 영문/로마자 표기는 절대 금지합니다.
  (한글이 아니면 식약처 식품영양성분DB 검색이 실패하기 때문입니다. 예: "Bibimbap"이 아니라 "비빔밥")
- description은 1~2문장, 한국어로 작성합니다.
- ingredients는 한국어 재료명 배열입니다.
- estimated_weight_g는 예상 중량(그램, 숫자만).
- estimated_servings는 예상 인분 수(숫자만).

예시 응답:
{
  "food_name": "비빔밥",
  "description": "여러 나물과 고추장을 넣고 비벼 먹는 한국 전통 요리",
  "ingredients": ["밥", "나물", "고추장", "계란"],
  "estimated_weight_g": 450,
  "estimated_servings": 1
}
"""

_FOOD_ANALYSIS_SCHEMA = {
    "type": "object",
    "properties": {
        "food_name": {"type": "string"},
        "description": {"type": "string"},
        "ingredients": {"type": "array", "items": {"type": "string"}},
        "estimated_weight_g": {"type": "number"},
        "estimated_servings": {"type": "number"},
    },
    "required": ["food_name", "description", "ingredients", "estimated_weight_g", "estimated_servings"],
}

_NUTRITION_ESTIMATE_SCHEMA = {
    "type": "object",
    "properties": {
        "calorieKcal": {"type": "number"},
        "proteinG": {"type": "number"},
        "carbohydrateG": {"type": "number"},
        "fatG": {"type": "number"},
    },
    "required": ["calorieKcal", "proteinG", "carbohydrateG", "fatG"],
}

_MIME_TYPES = {
    "jpg": "image/jpeg",
    "jpeg": "image/jpeg",
    "png": "image/png",
    "webp": "image/webp",
}


def _get_client() -> genai.Client:
    return genai.Client(api_key=os.environ["GEMINI_API_KEY"])


def _get_model() -> str:
    return os.environ.get("GEMINI_MODEL", "gemini-3.5-flash-lite")


def _strip_markdown_code_fence(text: str) -> str:
    """Gemini가 ```json ... ``` 형태로 코드블록을 섞어 반환하는 경우를 대비해 제거한다."""
    stripped = text.strip()
    if stripped.startswith("```"):
        lines = stripped.splitlines()
        if lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        stripped = "\n".join(lines).strip()
    return stripped


def analyze_food_image(image_path: str) -> dict:
    """Gemini Vision으로 음식 정보 분석. 실패 시 예외를 던진다 (호출부에서 fallback 처리)."""
    ext = image_path.rsplit(".", 1)[-1].lower()
    mime_type = _MIME_TYPES.get(ext, "image/jpeg")

    with open(image_path, "rb") as f:
        image_bytes = f.read()

    try:
        client = _get_client()
        response = client.models.generate_content(
            model=_get_model(),
            contents=[
                types.Part.from_bytes(data=image_bytes, mime_type=mime_type),
                _FOOD_ANALYSIS_PROMPT,
            ],
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=_FOOD_ANALYSIS_SCHEMA,
            ),
        )
    except Exception:
        logger.exception("Gemini Vision 호출 실패 (image_path=%s)", image_path)
        raise

    try:
        return json.loads(_strip_markdown_code_fence(response.text))
    except (json.JSONDecodeError, AttributeError):
        logger.exception("Gemini Vision 응답 JSON 파싱 실패. 원본 응답: %r", getattr(response, "text", None))
        raise


def estimate_nutrition(food_name: str) -> dict:
    """식약처 조회 실패 시 Gemini에게 영양정보 추정을 요청. 실패 시 예외를 던진다.

    반환 dict는 routes.py에서 그대로 nutrition에 병합되므로 PRD §9 키 이름
    (calorieKcal/proteinG/carbohydrateG/fatG, camelCase)을 그대로 사용해야 한다.
    """
    prompt = f'"{food_name}" 1인분의 예상 영양정보를 추정해서 JSON으로 응답하세요.'

    try:
        client = _get_client()
        response = client.models.generate_content(
            model=_get_model(),
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=_NUTRITION_ESTIMATE_SCHEMA,
            ),
        )
    except Exception:
        logger.exception("Gemini 영양정보 추정 호출 실패 (food_name=%s)", food_name)
        raise

    try:
        return json.loads(_strip_markdown_code_fence(response.text))
    except (json.JSONDecodeError, AttributeError):
        logger.exception("Gemini 영양정보 추정 응답 JSON 파싱 실패. 원본 응답: %r", getattr(response, "text", None))
        raise
