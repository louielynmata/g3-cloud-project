// src/App.jsx
// This is the "router" of the app.
// It doesn't use React Router — just conditional rendering based on auth state.
// The logic is: if logged in → Dashboard. If not → Login/Register.

import { useState } from "react";
import {
  Chart as ChartJS,
  ArcElement,
  BarElement,
  CategoryScale,
  LinearScale,
  LineElement,
  PointElement,
  Tooltip,
  Legend,
} from "chart.js";

import { useAuth } from "./context/AuthContext";
import Dashboard from "./pages/Dashboard";
import LoginPage from "./pages/LoginPage";
import RegisterPage from "./pages/RegisterPage";

// Register ChartJS once for the entire app (unchanged from before)
ChartJS.register(
  ArcElement,
  BarElement,
  CategoryScale,
  LinearScale,
  LineElement,
  PointElement,
  Tooltip,
  Legend,
);

function App() {
  // Which auth form to show when not logged in: "login" or "register"
  const [authView, setAuthView] = useState("login");

  // Read auth state from Context
  // user = null means "not logged in"
  // isLoading means we're still checking localStorage on first render
  const { user, isLoading } = useAuth();

  // While checking localStorage, show nothing (or a spinner)
  // Without this, you'd see a flash of the login page even for already-logged-in users
  if (isLoading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <p className="text-gray-400 text-sm">Loading...</p>
      </div>
    );
  }

  // If logged in, show the dashboard
  if (user) {
    return <Dashboard />;
  }

  // Not logged in — show login or register based on authView state
  if (authView === "register") {
    return <RegisterPage onSwitchToLogin={() => setAuthView("login")} />;
  }

  return <LoginPage onSwitchToRegister={() => setAuthView("register")} />;
}

export default App;
