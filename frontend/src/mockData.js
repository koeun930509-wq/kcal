// PRD §9 AnalyzeResponse 스키마와 동일한 형태의 목업 데이터.
// 백엔드 연결 전, 화면을 먼저 완성하기 위한 임시 데이터입니다 (CLAUDE.md Build order 1단계).
export const MOCK_ANALYZE_RESPONSE = {
  food: {
    name: "김치찌개",
    description: "돼지고기와 김치를 넣고 끓인 얼큰한 찌개 요리",
    ingredients: ["돼지고기", "김치", "두부", "대파"],
    estimatedWeightG: 450,
    estimatedServings: 1,
  },
  nutrition: {
    calorieKcal: 320,
    proteinG: 18.5,
    carbohydrateG: 12.3,
    fatG: 21.0,
    source: "public_api",
  },
  exercises: [
    { name: "걷기", metValue: 3.8, durationMinutes: 62 },
    { name: "달리기", metValue: 8.0, durationMinutes: 30 },
    { name: "자전거", metValue: 6.0, durationMinutes: 40 },
    { name: "수영", metValue: 7.0, durationMinutes: 34 },
    { name: "줄넘기", metValue: 10.0, durationMinutes: 24 },
  ],
  warnings: [],
};

// 두 번째 목업(AI 추정치 케이스) - 출처 배지/파이차트 값 차이를 화면에서 확인하기 위한 예비 데이터.
export const MOCK_ANALYZE_RESPONSE_2 = {
  food: {
    name: "불고기",
    description: "얇게 썬 소고기를 간장 양념에 재워 구운 요리",
    ingredients: ["소고기", "양파", "당근", "간장", "설탕"],
    estimatedWeightG: 300,
    estimatedServings: 2,
  },
  nutrition: {
    calorieKcal: 480,
    proteinG: 32.0,
    carbohydrateG: 20.5,
    fatG: 28.0,
    source: "ai_estimated",
  },
  exercises: [
    { name: "걷기", metValue: 3.8, durationMinutes: 93 },
    { name: "달리기", metValue: 8.0, durationMinutes: 44 },
    { name: "자전거", metValue: 6.0, durationMinutes: 59 },
    { name: "수영", metValue: 7.0, durationMinutes: 51 },
    { name: "줄넘기", metValue: 10.0, durationMinutes: 36 },
  ],
  warnings: [],
};
