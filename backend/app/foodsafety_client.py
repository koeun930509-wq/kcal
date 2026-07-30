import difflib
import logging
import os
import re

import requests

logger = logging.getLogger(__name__)

_SIMILARITY_THRESHOLD = 0.6


def _normalize(text: str) -> str:
    return text.replace(" ", "")


def _search(food_name: str, api_key: str, base_url: str, timeout: int) -> list[dict]:
    """식약처 식품영양성분DB 검색 1회 호출. body.items 배열을 그대로 반환 (없으면 빈 리스트).

    API 호출 자체가 실패하면 빈 리스트를 반환한다.
    """
    params = {
        "serviceKey": api_key,
        "pageNo": 1,
        "numOfRows": 10,
        "type": "json",
        "FOOD_NM_KR": food_name,
    }

    try:
        resp = requests.get(base_url, params=params, timeout=timeout)
        resp.raise_for_status()
        data = resp.json()
    except (requests.RequestException, ValueError):
        logger.exception("식약처 API 호출 실패 (food_name=%s)", food_name)
        return []

    return data.get("body", {}).get("items") or []


def _pick_best_match(food_name: str, rows: list[dict]) -> dict | None:
    """검색 결과 후보 중 가장 적합한 항목을 고른다.

    1순위: 공백을 제거했을 때 완전히 같은 이름 (예: "김치 찌개" == "김치찌개")
    2순위: 유사도(difflib) 기준 가장 가까운 항목 - 단, 임계값 미만이면 채택하지 않는다.
           (DB에 그 음식의 단독 항목이 아예 없는 경우, 엉뚱한 하위분류를 억지로 매칭하지 않기 위함)
    """
    if not rows:
        return None

    normalized_target = _normalize(food_name)

    for row in rows:
        if _normalize(row.get("FOOD_NM_KR", "")) == normalized_target:
            return row

    candidates = {row["FOOD_NM_KR"]: row for row in rows if row.get("FOOD_NM_KR")}
    close_matches = difflib.get_close_matches(
        food_name, candidates.keys(), n=1, cutoff=_SIMILARITY_THRESHOLD
    )
    if close_matches:
        best_name = close_matches[0]
        logger.info("식약처 유사도 매칭: %r -> %r", food_name, best_name)
        return candidates[best_name]

    return None


def _parse_grams(value: str) -> float | None:
    """SERVING_SIZE 같은 "100g" 형태의 문자열에서 숫자만 추출한다."""
    match = re.search(r"[\d.]+", value)
    return float(match.group()) if match else None


def lookup_nutrition(food_name: str, weight_grams: float | None = None) -> dict | None:
    """식약처 식품영양성분DB 조회. 성공 시 영양정보 dict, 실패(0건/필드 누락/오류) 시 None 반환.

    실패로 간주하는 조건 (PRD §5.2):
    - API 호출 자체 실패 (네트워크/인증/타임아웃/5xx)
    - 검색 결과 0건, 또는 결과는 있으나 충분히 유사한 항목이 없음 (부분/유사 검색까지 모두 실패)
    - 결과는 있으나 필요한 필드(열량/탄수화물/단백질/지방/1회 제공량) 파싱 불가

    매칭 전략 (PRD §5.2 "정확 일치 -> 실패 시 부분/유사 검색"):
    1. 공백 제거 후 완전 일치하는 항목 우선 채택
    2. 없으면 유사도가 임계값 이상인 항목을 채택 (임계값 미만이면 매칭 실패로 간주해 None 반환 -
       예: "불고기" 검색 시 DB에 단독 항목이 없고 "덮밥_불고기" 등만 있다면, 부정확한 값을
       반환하는 대신 실패 처리하여 Gemini 추정으로 폴백시킨다)

    조회된 영양성분 값(AMT_NUM1~4)은 SERVING_SIZE(1회 제공량, 예: "100g") 기준이므로,
    weight_grams가 주어지면 weight_grams / SERVING_SIZE 비율로 실제 중량 기준으로 환산한다.
    weight_grams가 없으면 SERVING_SIZE 기준 값을 그대로 반환한다.

    성공 시 반환 dict는 routes.py에서 그대로 nutrition에 병합되므로 PRD §9 키 이름
    (calorieKcal/proteinG/carbohydrateG/fatG, camelCase)을 그대로 사용해야 한다.
    """
    base_url = os.environ.get(
        "FOOD_SAFETY_API_BASE_URL",
        "https://apis.data.go.kr/1471000/FoodNtrCpntDbInfo02/getFoodNtrCpntDbInq02",
    )
    api_key = os.environ["FOOD_SAFETY_API_KEY"]
    timeout = int(os.environ.get("EXTERNAL_API_TIMEOUT_SEC", "15"))

    # API 자체가 공백이 포함된 검색어에서 0건을 반환하는 경우가 있어(예: "김치 찌개"),
    # 정규화(공백 제거)한 검색어로 API를 호출한다. 매칭 비교도 정규화 기준으로 이뤄진다.
    rows = _search(_normalize(food_name), api_key, base_url, timeout)
    row = _pick_best_match(food_name, rows)

    if row is None:
        return None

    try:
        calorie_kcal = float(row["AMT_NUM1"])
        carbohydrate_g = float(row["AMT_NUM2"])
        protein_g = float(row["AMT_NUM3"])
        fat_g = float(row["AMT_NUM4"])
        serving_size_g = _parse_grams(row["SERVING_SIZE"])
    except (KeyError, TypeError, ValueError):
        logger.warning("식약처 응답에서 영양성분 필드를 파싱할 수 없습니다 (food_name=%s): %r", food_name, row)
        return None

    if not serving_size_g or serving_size_g <= 0:
        logger.warning("식약처 응답 SERVING_SIZE가 유효하지 않습니다 (food_name=%s): %r", food_name, row.get("SERVING_SIZE"))
        return None

    ratio = (weight_grams / serving_size_g) if weight_grams else 1.0

    return {
        "calorieKcal": round(calorie_kcal * ratio, 1),
        "carbohydrateG": round(carbohydrate_g * ratio, 1),
        "proteinG": round(protein_g * ratio, 1),
        "fatG": round(fat_g * ratio, 1),
    }
