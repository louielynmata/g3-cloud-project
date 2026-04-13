// src/pages/LoginPage.jsx
// Handles both Email/Password login and Google OAuth login.
//
// The mental model for this component:
// - It owns the form state (email, password, error, loading)
// - On success, it calls login() from AuthContext, which updates global state
// - App.jsx is watching that global state and will switch to Dashboard

import { useState } from "react";
import { GoogleLogin } from "@react-oauth/google";
import { loginUser, loginWithGoogle } from "../services/api/auth";
import { useAuth } from "../context/AuthContext";
import {
  normalizeEmail,
  validateEmail,
  validateLoginForm,
  validateLoginPassword,
} from "../utils/validation";

export default function LoginPage({ onSwitchToRegister }) {
  // Local state — only this component needs to know about the form values
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [fieldErrors, setFieldErrors] = useState({ email: "", password: "" });
  const [isLoading, setIsLoading] = useState(false);

  // Get the login function from global auth context
  const { login } = useAuth();

  async function handleEmailLogin(e) {
    // Prevent the HTML form from doing a page reload (default browser behavior)
    e.preventDefault();
    setError("");
    const nextFieldErrors = validateLoginForm({ email, password });
    setFieldErrors(nextFieldErrors);

    if (nextFieldErrors.email || nextFieldErrors.password) {
      return;
    }

    setIsLoading(true);

    try {
      // Call our auth service, which calls POST /api/auth/login
      const result = await loginUser({
        email: normalizeEmail(email),
        password,
      });

      // result = { success: true, token: "...", user: { id, email, name } }
      // Store in context (and localStorage) — this triggers App.jsx to show Dashboard
      login(result.token, result.user);
    } catch (err) {
      // Show the error message from the backend
      // e.g. "Invalid credentials" or "User not found"
      setError(err.message || "Login failed");
    } finally {
      setIsLoading(false);
    }
  }

  async function handleGoogleSuccess(credentialResponse) {
    // credentialResponse.credential is the id_token from Google
    // We send this to our backend, which verifies it and returns our own JWT
    setError("");
    setIsLoading(true);

    try {
      const result = await loginWithGoogle(credentialResponse.credential);
      login(result.token, result.user);
    } catch (err) {
      setError(err.message || "Google login failed");
    } finally {
      setIsLoading(false);
    }
  }

  function handleGoogleError() {
    setError("Google login was cancelled or failed");
  }

  function handleEmailChange(e) {
    const nextValue = e.target.value;
    setEmail(nextValue);
    setFieldErrors((current) => ({
      ...current,
      email: nextValue ? validateEmail(nextValue) : "",
    }));
  }

  function handlePasswordChange(e) {
    const nextValue = e.target.value;
    setPassword(nextValue);
    setFieldErrors((current) => ({
      ...current,
      password: validateLoginPassword(nextValue),
    }));
  }

  return (
    <div className="min-h-screen bg-gray-50 flex items-center justify-center p-4">
      <div className="bg-white rounded-xl shadow-md p-8 w-full max-w-md space-y-6">
        {/* Header */}
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Sign In</h1>
          <p className="text-sm text-gray-500 mt-1">
            Diet Analytics Dashboard — Group 3
          </p>
        </div>

        {/* Error message */}
        {error && (
          <div className="bg-red-50 border border-red-200 text-red-700 text-sm px-4 py-3 rounded-md">
            {error}
          </div>
        )}

        {/* Email/Password form */}
        <form onSubmit={handleEmailLogin} className="space-y-4" noValidate>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Email
            </label>
            <input
              type="email"
              value={email}
              onChange={handleEmailChange}
              onBlur={() =>
                setFieldErrors((current) => ({
                  ...current,
                  email: validateEmail(email),
                }))
              }
              aria-invalid={Boolean(fieldErrors.email)}
              autoComplete="email"
              className={`w-full rounded-md border px-3 py-2 text-sm focus:outline-none focus:ring-2 ${
                fieldErrors.email
                  ? "border-red-300 focus:ring-red-500"
                  : "focus:ring-indigo-500"
              }`}
              placeholder="you@example.com"
            />
            {fieldErrors.email && (
              <p className="mt-1 text-sm text-red-600">{fieldErrors.email}</p>
            )}
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Password
            </label>
            <input
              type="password"
              value={password}
              onChange={handlePasswordChange}
              onBlur={() =>
                setFieldErrors((current) => ({
                  ...current,
                  password: validateLoginPassword(password),
                }))
              }
              aria-invalid={Boolean(fieldErrors.password)}
              autoComplete="current-password"
              className={`w-full rounded-md border px-3 py-2 text-sm focus:outline-none focus:ring-2 ${
                fieldErrors.password
                  ? "border-red-300 focus:ring-red-500"
                  : "focus:ring-indigo-500"
              }`}
              placeholder="••••••••"
            />
            {fieldErrors.password && (
              <p className="mt-1 text-sm text-red-600">{fieldErrors.password}</p>
            )}
          </div>

          <button
            type="submit"
            disabled={isLoading}
            className="w-full bg-indigo-600 text-white rounded-md px-4 py-2 text-sm font-medium hover:bg-indigo-700 disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {isLoading ? "Signing in..." : "Sign In"}
          </button>
        </form>

        {/* Divider */}
        <div className="flex items-center gap-3">
          <div className="flex-1 border-t border-gray-200" />
          <span className="text-xs text-gray-400">OR</span>
          <div className="flex-1 border-t border-gray-200" />
        </div>

        {/* Google OAuth button — rendered by @react-oauth/google */}
        {/* This renders the official Google button with the Google logo */}
        <div className="flex justify-center">
          <GoogleLogin
            onSuccess={handleGoogleSuccess}
            onError={handleGoogleError}
            useOneTap={false}
          />
        </div>

        {/* Switch to Register */}
        <p className="text-sm text-center text-gray-500">
          Don't have an account?{" "}
          <button
            onClick={onSwitchToRegister}
            className="text-indigo-600 hover:underline font-medium"
          >
            Create one
          </button>
        </p>
      </div>
    </div>
  );
}
