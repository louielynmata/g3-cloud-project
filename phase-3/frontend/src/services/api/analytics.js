// src/services/analytics.js

import { apiRequest } from "./client";
// Keep mocks outside the page.
// This makes it easier to replace later with MSW or real API calls.
const MOCK_ANALYTICS = {
  labels: ["Diet A", "Diet B", "Diet C"],
  calories_by_diet: [1200, 1500, 1800],
  weight_trend: [70, 68, 65],
  protein_distribution: [30, 40, 30],
  execution_time: 120,
};

const USE_MOCK_ANALYTICS = false; // Set to true to use mock data instead of real API calls

// Normalize backend data once here.
// UI should prefer camelCase and predictable defaults.
function normalizeAnalytics(raw) {
  return {
    labels: raw.labels ?? [],
    caloriesByDiet: raw.calories_by_diet ?? [],
    weightTrend: raw.weight_trend ?? [],
    proteinDistribution: raw.protein_distribution ?? [],
    executionTime: raw.execution_time ?? 0,
  };
}

export async function loadAnalytics() {
  const raw = USE_MOCK_ANALYTICS
    ? MOCK_ANALYTICS
    : await apiRequest("/api/analyze");

  return normalizeAnalytics(raw);
}

export async function loadRecipes({
  query = "",
  dietType = "all",
  page = 1,
  perPage = 6,
} = {}) {
  const params = new URLSearchParams({
    q: query,
    diet_type: dietType.toLowerCase() === "all" ? "all" : dietType,
    page: String(page),
    per_page: String(perPage),
  });

  return apiRequest(`/api/recipes?${params.toString()}`);
}

export async function loadClusters() {
  const raw = await apiRequest("/api/clusters");

  return {
    clusters: raw.clusters ?? [],
  };
}
