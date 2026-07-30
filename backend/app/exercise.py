import math

from .constants import DEFAULT_BODY_WEIGHT_KG, EXERCISE_MET_TABLE


def calculate_exercise_durations(calorie_kcal: float) -> list[dict]:
    """PRD §4.3 MET 공식: kcal/min = (MET * 체중kg * 3.5) / 200"""
    results = []
    for exercise in EXERCISE_MET_TABLE:
        kcal_per_min = (exercise["metValue"] * DEFAULT_BODY_WEIGHT_KG * 3.5) / 200
        duration_minutes = math.ceil(calorie_kcal / kcal_per_min)
        results.append(
            {
                "name": exercise["name"],
                "metValue": exercise["metValue"],
                "durationMinutes": duration_minutes,
            }
        )
    return results
