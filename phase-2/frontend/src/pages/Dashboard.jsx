// src/pages/Dashboard.jsx

import { useEffect, useState } from "react";
import { loadAnalytics } from "../services/api/analytics";

import BarChart from "../components/BarChart";
import LineChart from "../components/LineChart";
import PieChart from "../components/PieChart";

export default function Dashboard() {
  // State var
  const [analytics, setAnalytics] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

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

  // State handling for loading, error, and no data scenarios.
  if (loading)
    return <div className="p-6 text-gray-500">Loading analytics...</div>;

  if (error) return <div className="p-6 text-red-500">Error: {error}</div>;

  if (!analytics)
    return <div className="p-6 text-gray-500">No analytics available.</div>;

  // MAP for transforming normalized analytics data into chart-friendly formats.
  const barData = {
    labels: analytics.labels,
    datasets: [
      {
        label: "Calories by Diet",
        data: analytics.caloriesByDiet,
        backgroundColor: "#4F46E5",
      },
    ],
  };

  const lineData = {
    labels: analytics.labels,
    datasets: [
      {
        label: "Weight Trend",
        data: analytics.weightTrend,
        borderColor: "#059669",
        backgroundColor: "rgba(5, 150, 105, 0.2)",
      },
    ],
  };

  const pieData = {
    labels: analytics.labels,
    datasets: [
      {
        label: "Protein Distribution",
        data: analytics.proteinDistribution,
        backgroundColor: ["#F59E0B", "#10B981", "#3B82F6"],
      },
    ],
  };

  // Return JSX
  return (
    <div className="min-h-screen bg-gray-50 p-6">
      <div className="mx-auto max-w-7xl space-y-6">
        {/* Header */}
        <div className="flex items-center justify-between">
          <div className="space-y-3">
            <h1 className="text-3xl font-semibold text-gray-900">
              Group 3 - Diet Analytics Dashboard
            </h1>
            <h2>by Maxwell Anaruagu, Rocky McGoey, and Louie Mata</h2>
            <p className="text-sm text-gray-500">
              Execution Time: {analytics.executionTime} ms
            </p>
          </div>

          <button className="rounded-md bg-indigo-600 px-4 py-2 text-sm font-medium text-white shadow hover:bg-indigo-700">
            Refresh
          </button>
        </div>

        {/* Charts */}
        <div className="grid gap-6 md:grid-cols-2 xl:grid-cols-3">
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
        </div>
      </div>
    </div>
  );
}
