import { useEffect, useRef, useState } from "react";
import NutritionPieChart from "./NutritionPieChart";

const SOURCE_LABEL = {
  public_api: "공공데이터(식약처)",
  ai_estimated: "AI 추정",
  default: "기본값",
};

function useCountUp(target, duration = 800) {
  const [value, setValue] = useState(0);
  const rafRef = useRef(null);

  useEffect(() => {
    const to = Number(target) || 0;
    const start = performance.now();

    function tick(now) {
      const progress = Math.min((now - start) / duration, 1);
      const eased = 1 - Math.pow(1 - progress, 3);
      setValue(to * eased);
      if (progress < 1) {
        rafRef.current = requestAnimationFrame(tick);
      }
    }

    rafRef.current = requestAnimationFrame(tick);
    return () => cancelAnimationFrame(rafRef.current);
  }, [target, duration]);

  return Math.round(value);
}

function formatDuration(minutes) {
  const h = Math.floor(minutes / 60);
  const m = minutes % 60;
  if (h === 0) return `${m}분`;
  if (m === 0) return `${h}시간`;
  return `${h}시간 ${m}분`;
}

export default function ResultDashboard({ result }) {
  const { food, nutrition, exercises, warnings } = result;
  const animatedCalorie = useCountUp(nutrition.calorieKcal);
  const animatedProtein = useCountUp(nutrition.proteinG);
  const animatedCarbohydrate = useCountUp(nutrition.carbohydrateG);
  const animatedFat = useCountUp(nutrition.fatG);

  return (
    <div className="result-dashboard">
      {warnings?.length > 0 && (
        <ul className="warnings">
          {warnings.map((w, i) => (
            <li key={i}>{w}</li>
          ))}
        </ul>
      )}

      <section className="card">
        <h2 className="food-info-title">🍽 음식 정보</h2>
        <p>
          <strong>이름:</strong> {food.name}
        </p>
        <p>
          <strong>설명:</strong> {food.description}
        </p>
        <div className="tag-list">
          {food.ingredients.map((ingredient) => (
            <span key={ingredient} className="tag">
              {ingredient}
            </span>
          ))}
        </div>
        <p>
          <strong>예상 중량:</strong> {food.estimatedWeightG ?? "-"}g &nbsp;|&nbsp;
          <strong>예상 인분:</strong> {food.estimatedServings ?? "-"}인분
        </p>
      </section>

      <section className="card">
        <div className="card__header">
          <h2>🔥 영양정보</h2>
          <span className={`badge badge--${nutrition.source}`}>{SOURCE_LABEL[nutrition.source]}</span>
        </div>
        <div className="stat-row">
          <div className="stat-tile">
            <p className="stat-tile__label">칼로리</p>
            <p className="stat-tile__value">{animatedCalorie}kcal</p>
          </div>
          <div className="stat-tile">
            <p className="stat-tile__label">단백질</p>
            <p className="stat-tile__value">{animatedProtein}g</p>
          </div>
          <div className="stat-tile">
            <p className="stat-tile__label">탄수화물</p>
            <p className="stat-tile__value">{animatedCarbohydrate}g</p>
          </div>
          <div className="stat-tile">
            <p className="stat-tile__label">지방</p>
            <p className="stat-tile__value">{animatedFat}g</p>
          </div>
        </div>
        <NutritionPieChart nutrition={nutrition} />
      </section>

      <section className="card">
        <h2>🏃 이 칼로리를 소비하려면</h2>
        <ul className="exercise-list">
          {exercises.map((exercise) => (
            <li key={exercise.name}>
              <span>{exercise.name}</span>
              <span className="exercise-duration">{formatDuration(exercise.durationMinutes)}</span>
            </li>
          ))}
        </ul>
      </section>
    </div>
  );
}
