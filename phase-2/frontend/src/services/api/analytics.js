// src/services/api/analytics.js

import { apiRequest } from "./client";

export const getAnalytics = async () => {
  return await apiRequest("/api/mock-analyze");
};
