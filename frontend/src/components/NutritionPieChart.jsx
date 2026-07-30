import { useEffect, useRef, useState } from "react";
import { Cell, Legend, Pie, PieChart, ResponsiveContainer, Tooltip } from "recharts";

const COLORS = {
  proteinG: "#ff7a1a",
  carbohydrateG: "#ffb98a",
  fatG: "#ffe3cc",
};

const LABELS = {
  proteinG: "단백질",
  carbohydrateG: "탄수화물",
  fatG: "지방",
};

export default function NutritionPieChart({ nutrition }) {
  const wrapperRef = useRef(null);
  const [isReady, setIsReady] = useState(false);

  useEffect(() => {
    setIsReady(false);
    const el = wrapperRef.current;
    if (!el) return;

    const observer = new ResizeObserver((entries) => {
      if (entries[0]?.contentRect.width > 0) {
        setIsReady(true);
      }
    });
    observer.observe(el);
    return () => observer.disconnect();
  }, [nutrition]);

  const data = ["proteinG", "carbohydrateG", "fatG"].map((key) => ({
    key,
    name: LABELS[key],
    value: nutrition[key],
  }));

  return (
    <div className="pie-chart-wrapper" ref={wrapperRef}>
      {!isReady && (
        <div className="pie-chart-spinner" role="status" aria-label="차트 로딩 중">
          <span className="spinner" />
        </div>
      )}
      {isReady && (
        <ResponsiveContainer width="100%" height={270}>
          <PieChart margin={{ top: 20, bottom: 0, left: 20, right: 20 }}>
            <Pie data={data} dataKey="value" nameKey="name" cx="50%" cy="45%" outerRadius={78} label>
              {data.map((entry) => (
                <Cell key={entry.key} fill={COLORS[entry.key]} />
              ))}
            </Pie>
            <Tooltip formatter={(value) => `${value}g`} />
            <Legend wrapperStyle={{ fontSize: 13 }} />
          </PieChart>
        </ResponsiveContainer>
      )}
    </div>
  );
}
