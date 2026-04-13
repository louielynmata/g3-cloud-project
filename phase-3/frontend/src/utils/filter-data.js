//src/utils/filter-data.js
export default function filterData(analytics, selectedDiet, searchTerm = "") {
  // error handling
  if (!analytics) {
    return {
      labels: [],
      calories: [],
      weight: [],
      protein: [],
    };
  }

  const normalizedSearch = searchTerm.trim().toLowerCase();

  const indices = analytics.labels
    .map((label, i) => ({ label, i }))
    .filter(({ label }) => selectedDiet === "All" || label === selectedDiet)
    .filter(
      ({ label }) =>
        normalizedSearch === "" ||
        label.toLowerCase().includes(normalizedSearch),
    )
    .map(({ i }) => i);

  return {
    labels: indices.map((i) => analytics.labels[i]),
    calories: indices.map((i) => analytics.caloriesByDiet[i]),
    weight: indices.map((i) => analytics.weightTrend[i]),
    protein: indices.map((i) => analytics.proteinDistribution[i]),
  };
}
