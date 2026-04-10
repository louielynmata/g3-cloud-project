// src/context/AuthContext.jsx
// This is the "single source of truth" for who is logged in.
//
// The mental model: think of Context as a global variable that React
// can "subscribe" components to. When the value changes (login/logout),
// every component that calls useAuth() automatically re-renders.

import { createContext, useContext, useState, useEffect } from "react";
import { logoutUser } from "../services/api/auth";

// The Context object itself — just a container.
// We export it so the Provider can set values on it.
const AuthContext = createContext(null);

/**
 * AuthProvider wraps the entire app and holds auth state.
 * Children can read this state via useAuth().
 */
export function AuthProvider({ children }) {
  // null means "we haven't checked yet"
  // false means "no user" (checked and not logged in)
  // object means "logged in user"
  const [user, setUser] = useState(null);
  const [isLoading, setIsLoading] = useState(true); // Are we checking localStorage?

  // On first render, check if there's already a stored token.
  // This handles the case where the user refreshes the page —
  // without this, they'd be logged out every page reload.
  useEffect(() => {
    const storedUser = localStorage.getItem("auth_user");
    const storedToken = localStorage.getItem("auth_token");

    if (storedUser && storedToken) {
      try {
        // Parse the stored user JSON back to an object
        setUser(JSON.parse(storedUser));
      } catch {
        // Corrupted data — clear it
        localStorage.removeItem("auth_user");
        localStorage.removeItem("auth_token");
      }
    }

    // Done checking — even if no user found, stop showing "loading"
    setIsLoading(false);
  }, []); // [] means run once on mount, not on every render

  /**
   * Called after a successful login or registration.
   * Stores the token and user in localStorage AND in state.
   */
  function login(token, userData) {
    localStorage.setItem("auth_token", token);
    localStorage.setItem("auth_user", JSON.stringify(userData));
    setUser(userData); // This triggers a re-render everywhere useAuth() is used
  }

  /**
   * Called when the user clicks logout.
   */
  function logout() {
    logoutUser(); // clears localStorage
    setUser(null); // triggers re-render — App.jsx will show LoginPage again
  }

  // The value object is what consumers get when they call useAuth().
  // We pass both state and functions so components can both read AND act.
  const value = { user, isLoading, login, logout };

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

/**
 * Custom hook — the only way components should access auth state.
 *
 * Usage:
 *   const { user, login, logout } = useAuth();
 *
 * Why a custom hook instead of directly importing AuthContext?
 * It gives us a place to add the "must be inside Provider" guard,
 * and it's a cleaner API for consumers.
 */
export function useAuth() {
  const context = useContext(AuthContext);
  if (context === null) {
    throw new Error("useAuth() must be used inside an <AuthProvider>");
  }
  return context;
}
