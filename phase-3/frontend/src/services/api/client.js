// src/services/api/client.js
// fetch wrapper

// Get base URL from environment var
const API_BASE_URL = import.meta.env.VITE_API_BASE_URL;

// API wrapper
export const apiRequest = async (endpoint, options = {}) => {
  const normalizedBaseUrl = (API_BASE_URL || "").replace(/\/+$/, "");
  const normalizedEndpoint = endpoint.startsWith("/")
    ? endpoint
    : `/${endpoint}`;
  const url = `${normalizedBaseUrl}${normalizedEndpoint}`;

  const controller = new AbortController();
  const timeoutId = setTimeout(() => controller.abort(), 10000); // 10 second timeout

  try {
    // Read token from localStorage on every request.
    // We do this inside the function (not at module load time) because
    // the token may be set after the module is first imported.
    const token = localStorage.getItem("auth_token");

    const response = await fetch(url, {
      method: options.method || "GET",
      headers: {
        "Content-Type": "application/json",
        // Attach Bearer token if one exists.
        // The backend's verify_jwt_token() reads this header.
        ...(token ? { Authorization: `Bearer ${token}` } : {}),
        ...(options.headers || {}),
      },
      body: options.body ? JSON.stringify(options.body) : undefined,
      signal: controller.signal, // Add signal for cancellation
    });

    if (!response.ok) {
      const errorData = await response.json().catch(() => ({})); // Try to parse error details, but ignore if it fails

      throw new Error(
        errorData.error || errorData.message || `HTTP ${response.status}`,
      );
    }

    // Parse JSON response
    return await response.json();
  } catch (error) {
    if (error.name === "AbortError") {
      throw new Error("Request timed out");
    }
    throw new Error(error.message || "Network error occurred");
  } finally {
    clearTimeout(timeoutId);
  }
};
