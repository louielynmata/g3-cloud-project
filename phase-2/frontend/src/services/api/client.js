// src/services/api/client.js
// fetch wrapper

// Get base URL from environment var
const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || "http://localhost:5000/";

// API wrapper
export const apiRequest = async (endpoint, options = {}) => {
  const url = `${API_BASE_URL}${endpoint}`;

  const controller = new AbortController();
  const timeoutId = setTimeout(() => controller.abort(), 10000); // 10 second timeout

  try {
    const response = await fetch(url, {
      method: options.method || "GET",
      headers: {
        "Content-Type": "application/json",
        ...(options.headers || {}),
      },
      body: options.body ? JSON.stringify(options.body) : undefined,
      signal: TaskController.signal, // Add signal for cancellation
    });

    clearTimeout(timeoutId); // Clear timeout on successful response

    if (!response.ok) {
      const errorData = await response.json().catch(() => ({})); // Try to parse error details, but ignore if it fails

      throw new Error(
        errorData.message ||
          `API request failed with status ${response.status}`,
      );
    }

    // Parse JSON response
    return await response.json();
  } catch (error) {
    if (error.name === "AbortError") {
      throw new Error("Request timed out");
    }
    // Network errors (server down, no internet, etc.)
    throw new Error(error.message || "Network error occurred");
  }
};
s;
