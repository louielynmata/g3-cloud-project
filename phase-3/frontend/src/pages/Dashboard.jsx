// src/pages/Dashboard.jsx

import { useAuth } from "../context/AuthContext";

import { useEffect, useState } from "react";
import { loadAnalytics } from "../services/api/analytics";
import filterData from "../utils/filter-data";

import BarChart from "../components/BarChart";
import LineChart from "../components/LineChart";
import PieChart from "../components/PieChart";

export default function Dashboard() {
  // State var
  const [analytics, setAnalytics] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  // conceptual pattern only
  const [selectedDiet, setSelectedDiet] = useState("All");

  const { user, logout } = useAuth();

  // This effect runs once on component mount to load analytics data.
  // It uses an "ignore" flag to prevent state updates if the component unmounts before the async operation completes.
  useEffect(() => {
    let ignore = false;

    async function run() {
      try {
        setLoading(true);
        setError("");

        const result = await loadAnalytics();

        if (!ignore) {
          setAnalytics(result);
        }
      } catch (err) {
        if (!ignore) {
          setError(err.message || "Failed to load analytics");
        }
      } finally {
        if (!ignore) {
          setLoading(false);
        }
      }
    }

    run();

    return () => {
      ignore = true;
    };
  }, []);

  // Return variables
  const PageHeader = () => (
    <header className="flex items-center justify-between pb-5 border-b border-slate-400">
      <div className="space-y-3">
        <h1 className="text-3xl font-semibold text-gray-900">
          Group 3 - Diet Analytics Dashboard
        </h1>
        <h2>by Maxwell Anaruagu, Rocky McGoey, and Louie Mata</h2>
      </div>
      {/* Right side: always present regardless of loading/error state */}
      <div className="flex flex-row items-center gap-4">
        {user && (
          <span className="text-sm text-gray-600 font-medium">
            {user.name || user.email}
          </span>
        )}
        <button
          className="rounded-md bg-red-100 px-4 py-2 text-sm font-medium text-red-700 shadow hover:bg-red-200"
          onClick={logout}
        >
          Logout
        </button>
      </div>
    </header>
  );

  // State handling for loading, error, and no data scenarios.
  if (loading)
    return (
      <main className="min-h-screen bg-gray-50 p-6">
        <div className="mx-auto max-w-7xl space-y-6">
          <PageHeader /> {/* ← user can always log out */}
          <div className="p-6 text-gray-500">Loading analytics...</div>
        </div>
      </main>
    );

  if (error)
    return (
      <main className="min-h-screen bg-gray-50 p-6">
        <div className="mx-auto max-w-7xl space-y-6">
          <PageHeader /> {/* ← user can always log out */}
          <div className="p-6 text-red-500">Error: {error}</div>
        </div>
      </main>
    );

  if (!analytics)
    return <div className="p-6 text-gray-500">No analytics available.</div>;

  // Apply filtering to all datasets using indices
  // Use the helper function
  const filteredData = filterData(analytics, selectedDiet);
  const filteredLabels = filteredData.labels;

  const filteredCalories = filteredData.calories;
  const filteredWeight = filteredData.weight;
  const filteredProtein = filteredData.protein;

  // MAP for transforming normalized analytics data into chart-friendly formats.
  const barData = {
    labels: filteredLabels,
    datasets: [
      {
        label: "Calories by Diet",
        data: filteredCalories,
        backgroundColor: "#4F46E5",
      },
    ],
  };

  const lineData = {
    labels: filteredLabels,
    datasets: [
      {
        label: "Weight Trend",
        data: filteredWeight,
        borderColor: "#059669",
        backgroundColor: "rgba(5, 150, 105, 0.2)",
      },
    ],
  };

  const pieData = {
    labels: filteredLabels,
    datasets: [
      {
        label: "Protein Distribution",
        data: filteredProtein,
        backgroundColor: ["#F59E0B", "#10B981", "#3B82F6"],
      },
    ],
  };

  // Handlers
  const handleRefresh = () => {
    setLoading(true);
    setAnalytics(null);
    setError("");
    // reuse your effect logic manually
    loadAnalytics()
      .then(setAnalytics)
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false));
  };

  const clearFilter = () => {
    setSelectedDiet("All");
  };

  // Return JSX
  return (
    <main className="min-h-screen bg-gray-50 p-6">
      <div className="mx-auto max-w-7xl space-y-6">
        {/* Header */}
        <header className="flex items-center justify-between pb-5 border-b border-slate-400">
          <div className="space-y-3">
            <h1 className="text-3xl font-semibold text-gray-900">
              Group 3 - Diet Analytics Dashboard
            </h1>
            <h2>by Maxwell Anaruagu, Rocky McGoey, and Louie Mata</h2>
            <p className="text-sm text-gray-500">
              Execution Time: {analytics.executionTime} ms
            </p>
          </div>

          {/* Right side: user info + action buttons */}
          <div className="flex flex-row items-center gap-4">
            {/* User display — rubric requires name shown in top right */}
            {user && (
              <span className="text-sm text-gray-600 font-medium">
                {user.name || user.email}
              </span>
            )}

            <button
              className="rounded-md bg-slate-200 px-4 py-2 text-sm font-medium text-slate-900 shadow hover:bg-gray-300"
              onClick={clearFilter}
            >
              Clear Filter
            </button>

            <button
              className="rounded-md bg-indigo-600 px-4 py-2 text-sm font-medium text-white shadow hover:bg-indigo-700"
              onClick={handleRefresh}
            >
              Refresh
            </button>

            {/* Logout button — rubric requires this in top right corner */}
            <button
              className="rounded-md bg-red-100 px-4 py-2 text-sm font-medium text-red-700 shadow hover:bg-red-200"
              onClick={logout}
            >
              Logout
            </button>
          </div>
        </header>

        {/* Charts */}
        <section className="space-y-6">
          <div className="flex flex-row gap-6 items-center">
            <select
              value={selectedDiet}
              onChange={(e) => setSelectedDiet(e.target.value)}
              className="border w-fit rounded px-3 py-2 text-sm shadow-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
            >
              <option value="All">All</option>
              {analytics.labels.map((label) => (
                <option key={label} value={label}>
                  {label}
                </option>
              ))}
            </select>
            <p className="text-slate-500">
              Please use the dropdown to filter details.
            </p>
          </div>
          <figure className="grid gap-6 md:grid-cols-2 xl:grid-cols-3">
            <div className="rounded-xl border bg-white p-4 shadow-sm">
              <h2 className="mb-3 text-sm font-medium text-gray-600">
                Calories by Diet
              </h2>
              <BarChart chartData={barData} />
            </div>

            <div className="rounded-xl border bg-white p-4 shadow-sm">
              <h2 className="mb-3 text-sm font-medium text-gray-600">
                Weight Trend
              </h2>
              <LineChart chartData={lineData} />
            </div>

            <div className="rounded-xl border bg-white p-4 shadow-sm">
              <h2 className="mb-3 text-sm font-medium text-gray-600">
                Protein Distribution
              </h2>
              <PieChart chartData={pieData} />
            </div>
          </figure>
        </section>
      </div>
    </main> // Main
  );
}
