// src/pages/RegisterPage.jsx
// Very similar to LoginPage, but calls the register endpoint.
// On success, the backend immediately returns a token (no separate login step needed).

import { useState } from "react";
import { GoogleLogin } from "@react-oauth/google";
import { registerUser, loginWithGoogle } from "../services/api/auth";
import { useAuth } from "../context/AuthContext";
import {
  normalizeEmail,
  validateEmail,
  validateStrongPassword,
  validateName,
  validateRegisterForm,
} from "../utils/validation";

export default function RegisterPage({ onSwitchToLogin }) {
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [fieldErrors, setFieldErrors] = useState({
    name: "",
    email: "",
    password: "",
  });
  const [isLoading, setIsLoading] = useState(false);

  const { login } = useAuth();

  async function handleRegister(e) {
    e.preventDefault();
    setError("");
    const nextFieldErrors = validateRegisterForm({ name, email, password });
    setFieldErrors(nextFieldErrors);

    if (
      nextFieldErrors.name ||
      nextFieldErrors.email ||
      nextFieldErrors.password
    ) {
      return;
    }

    setIsLoading(true);

    try {
      const result = await registerUser({
        email: normalizeEmail(email),
        password,
        name: name.trim(),
      });
      // Registration returns a token directly — user is immediately logged in
      login(result.token, result.user);
    } catch (err) {
      setError(err.message || "Registration failed");
    } finally {
      setIsLoading(false);
    }
  }

  // Google OAuth works the same for both login and register.
  // The backend checks if the email exists: if yes, logs in; if no, creates account.
  async function handleGoogleSuccess(credentialResponse) {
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

  function handleNameChange(e) {
    const nextValue = e.target.value;
    setName(nextValue);
    setFieldErrors((current) => ({
      ...current,
      name: nextValue ? validateName(nextValue) : "",
    }));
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
      password: nextValue ? validateStrongPassword(nextValue) : "",
    }));
  }

  return (
    <div className="min-h-screen bg-gray-50 flex items-center justify-center p-4">
      <div className="bg-white rounded-xl shadow-md p-8 w-full max-w-md space-y-6">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Create Account</h1>
          <p className="text-sm text-gray-500 mt-1">Diet Analytics Dashboard</p>
        </div>

        {error && (
          <div className="bg-red-50 border border-red-200 text-red-700 text-sm px-4 py-3 rounded-md">
            {error}
          </div>
        )}

        <form onSubmit={handleRegister} className="space-y-4" noValidate>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Full Name
            </label>
            <input
              type="text"
              value={name}
              onChange={handleNameChange}
              onBlur={() =>
                setFieldErrors((current) => ({
                  ...current,
                  name: validateName(name),
                }))
              }
              aria-invalid={Boolean(fieldErrors.name)}
              autoComplete="name"
              className={`w-full rounded-md border px-3 py-2 text-sm focus:outline-none focus:ring-2 ${
                fieldErrors.name
                  ? "border-red-300 focus:ring-red-500"
                  : "focus:ring-indigo-500"
              }`}
              placeholder="Your Name"
            />
            {fieldErrors.name && (
              <p className="mt-1 text-sm text-red-600">{fieldErrors.name}</p>
            )}
          </div>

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
                  password: validateStrongPassword(password),
                }))
              }
              aria-invalid={Boolean(fieldErrors.password)}
              autoComplete="new-password"
              className={`w-full rounded-md border px-3 py-2 text-sm focus:outline-none focus:ring-2 ${
                fieldErrors.password
                  ? "border-red-300 focus:ring-red-500"
                  : "focus:ring-indigo-500"
              }`}
              placeholder="Minimum 6 characters"
            />
            {fieldErrors.password && (
              <p className="mt-1 text-sm text-red-600">
                {fieldErrors.password}
              </p>
            )}
            {!fieldErrors.password && (
              <p className="mt-1 text-xs text-gray-500">
                Use 6+ characters with uppercase, lowercase, a number, and a
                special character. Spaces and unsupported characters are not
                allowed.
              </p>
            )}
          </div>

          <button
            type="submit"
            disabled={isLoading}
            className="w-full bg-indigo-600 text-white rounded-md px-4 py-2 text-sm font-medium hover:bg-indigo-700 disabled:opacity-50"
          >
            {isLoading ? "Creating account..." : "Create Account"}
          </button>
        </form>

        <div className="flex items-center gap-3">
          <div className="flex-1 border-t border-gray-200" />
          <span className="text-xs text-gray-400">OR</span>
          <div className="flex-1 border-t border-gray-200" />
        </div>

        <div className="flex justify-center">
          <GoogleLogin
            onSuccess={handleGoogleSuccess}
            onError={() => setError("Google login failed")}
          />
        </div>

        <p className="text-sm text-center text-gray-500">
          Already have an account?{" "}
          <button
            onClick={onSwitchToLogin}
            className="text-indigo-600 hover:underline font-medium"
          >
            Sign in
          </button>
        </p>
      </div>
    </div>
  );
}
