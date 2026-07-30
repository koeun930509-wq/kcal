import logging
import os
import uuid
from datetime import datetime, timezone

from flask import Blueprint, jsonify, request

from . import foodsafety_client, gemini_client
from .constants import ALLOWED_EXTENSIONS, DEFAULT_NUTRITION
from .exercise import calculate_exercise_durations

logger = logging.getLogger(__name__)

api_bp = Blueprint("api", __name__, url_prefix="/api")


@api_bp.get("/health")
def health():
    return jsonify({"status": "ok", "timestamp": datetime.now(timezone.utc).isoformat()})


@api_bp.post("/analyze")
def analyze():
    warnings = []

    image = request.files.get("image")
    if image is None or image.filename == "":
        return jsonify({"error": "MISSING_FILE", "message": "이미지 파일이 필요합니다."}), 400

    ext = image.filename.rsplit(".", 1)[-1].lower() if "." in image.filename else ""
    if ext not in ALLOWED_EXTENSIONS:
        return (
            jsonify(
                {
                    "error": "INVALID_FILE_TYPE",
                    "message": "지원하지 않는 파일 형식입니다. jpg, jpeg, png, webp만 업로드 가능합니다.",
                }
            ),
            400,
        )

    upload_dir = os.environ.get("UPLOAD_TMP_DIR", "backend/uploads")
    os.makedirs(upload_dir, exist_ok=True)
    max_size_bytes = int(os.environ.get("MAX_UPLOAD_SIZE_MB", "10")) * 1024 * 1024

    temp_filename = f"{uuid.uuid4().hex}.{ext}"
    temp_path = os.path.join(upload_dir, temp_filename)

    try:
        image.save(temp_path)

        if os.path.getsize(temp_path) > max_size_bytes:
            return jsonify({"error": "FILE_TOO_LARGE", "message": "파일 크기가 허용 용량을 초과합니다."}), 400

        # 1. Gemini Vision으로 음식 정보 분석
        try:
            food_info = gemini_client.analyze_food_image(temp_path)
        except Exception as e:
            logger.warning("Gemini Vision 분석 실패, 기본값으로 폴백합니다: %s", e)
            warnings.append("Gemini Vision 분석에 실패하여 음식 정보를 확인할 수 없습니다.")
            food_info = {
                "food_name": "알 수 없음",
                "description": "이미지 분석에 실패하여 상세 정보를 제공할 수 없습니다.",
                "ingredients": [],
                "estimated_weight_g": None,
                "estimated_servings": None,
            }

        food_name = food_info["food_name"]
        weight_grams = food_info["estimated_weight_g"]

        # 2. 식약처 식품영양성분DB 조회 (정확 일치 -> 부분/유사 검색은 client 내부에서 처리)
        nutrition = None
        try:
            nutrition = foodsafety_client.lookup_nutrition(food_name, weight_grams)
        except Exception as e:
            logger.warning("식약처 API 조회 실패, Gemini 추정으로 폴백합니다: %s", e)
            nutrition = None

        if nutrition is not None:
            nutrition["source"] = "public_api"
        else:
            # 3. 식약처 실패 시 Gemini 추정
            try:
                nutrition = gemini_client.estimate_nutrition(food_name)
                nutrition["source"] = "ai_estimated"
            except Exception:
                warnings.append("영양정보를 확인할 수 없어 기본값을 사용했습니다.")
                nutrition = dict(DEFAULT_NUTRITION)

        # 4. MET 공식으로 운동 소비 시간 계산
        exercises = calculate_exercise_durations(nutrition["calorieKcal"])

        return jsonify(
            {
                "food": {
                    "name": food_info["food_name"],
                    "description": food_info["description"],
                    "ingredients": food_info["ingredients"],
                    "estimatedWeightG": food_info["estimated_weight_g"],
                    "estimatedServings": food_info["estimated_servings"],
                },
                "nutrition": nutrition,
                "exercises": exercises,
                "warnings": warnings,
            }
        )
    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)
