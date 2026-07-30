import NutritionPieChart from "./NutritionPieChart";

const SOURCE_LABEL = {
  public_api: "공공데이터(식약처)",
  ai_estimated: "AI 추정",
  default: "기본값",
};

function formatDuration(minutes) {
  const h = Math.floor(minutes / 60);
  const m = minutes % 60;
  if (h === 0) return `${m}분`;
  if (m === 0) return `${h}시간`;
  return `${h}시간 ${m}분`;
}

export default function ResultDashboard({ result }) {
  const { food, nutrition, exercises, warnings } = result;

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
        <h2>🍽 음식 정보</h2>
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
            <p className="stat-tile__value">{nutrition.calorieKcal}kcal</p>
          </div>
          <div className="stat-tile">
            <p className="stat-tile__label">단백질</p>
            <p className="stat-tile__value">{nutrition.proteinG}g</p>
          </div>
          <div className="stat-tile">
            <p className="stat-tile__label">탄수화물</p>
            <p className="stat-tile__value">{nutrition.carbohydrateG}g</p>
          </div>
          <div className="stat-tile">
            <p className="stat-tile__label">지방</p>
            <p className="stat-tile__value">{nutrition.fatG}g</p>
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
