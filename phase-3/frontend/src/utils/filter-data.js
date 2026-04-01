//src/utils/filter-data.js
export default function filterData(analytics, selectedDiet) {
  // error handling
  if (!analytics) {
    return {
      labels: [],
      calories: [],
      weight: [],
      protein: [],
    };
  }

  const indices =
    selectedDiet === "All"
      ? analytics.labels.map((_, i) => i)
      : analytics.labels
          .map((l, i) => (l === selectedDiet ? i : -1))
          .filter((i) => i !== -1);

  return {
    labels: indices.map((i) => analytics.labels[i]),
    calories: indices.map((i) => analytics.caloriesByDiet[i]),
    weight: indices.map((i) => analytics.weightTrend[i]),
    protein: indices.map((i) => analytics.proteinDistribution[i]),
  };
}
