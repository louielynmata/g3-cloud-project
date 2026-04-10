// src/services/api/auth.js
// All auth-related API calls live here.
// The pattern matches analytics.js: normalize response shapes once,
// so the rest of the UI never has to know what the backend returns.

import { apiRequest } from "./client";

/**
 * Register a new user with email + password.
 * Returns { token, user: { id, email, name } }
 */
export async function registerUser({ email, password, name }) {
  return apiRequest("/api/auth/register", {
    method: "POST",
    body: { email, password, name },
  });
}

/**
 * Login with email + password.
 * Returns { token, user: { id, email, name } }
 */
export async function loginUser({ email, password }) {
  return apiRequest("/api/auth/login", {
    method: "POST",
    body: { email, password },
  });
}

/**
 * Authenticate with Google.
 * Receives the id_token from Google's OAuth popup,
 * sends it to our backend which verifies it with Google's API.
 * Returns { token, user: { id, email, name } }
 */
export async function loginWithGoogle(googleIdToken) {
  return apiRequest("/api/auth/google", {
    method: "POST",
    body: { token: googleIdToken },
  });
}

/**
 * Logout — clears local storage.
 * We don't need a backend call because our JWTs are stateless.
 * The token simply stops being sent once we clear it.
 */
export function logoutUser() {
  localStorage.removeItem("auth_token");
  localStorage.removeItem("auth_user");
}
