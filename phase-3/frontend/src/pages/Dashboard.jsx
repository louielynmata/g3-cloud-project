// src/pages/Dashboard.jsx

import { useAuth } from "../context/AuthContext";

import { Fragment, useEffect, useState } from "react";

import BarChart from "../components/BarChart";
import CleanupConfirmModal from "../components/CleanupConfirmModal";
import LineChart from "../components/LineChart";
import PieChart from "../components/PieChart";
import {
  loadAnalytics,
  loadClusters,
  loadRecipes,
} from "../services/api/analytics";
import filterData from "../utils/filter-data";
import {
  getDietSearchError,
  sanitizeTwoFactorCode,
  validateTwoFactorCode,
} from "../utils/validation";

export default function Dashboard() {
  // State var
  const [analytics, setAnalytics] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const [selectedDiet, setSelectedDiet] = useState("All");
  const [searchTerm, setSearchTerm] = useState("");
  const [currentPage, setCurrentPage] = useState(1);

  const [recipesData, setRecipesData] = useState(null);
  const [recipesLoading, setRecipesLoading] = useState(false);
  const [recipesError, setRecipesError] = useState("");
  const [clusterData, setClusterData] = useState([]);
  const [clustersLoading, setClustersLoading] = useState(false);
  const [clusterError, setClusterError] = useState("");
  const [hasLoadedClusters, setHasLoadedClusters] = useState(false);
  const [actionMessage, setActionMessage] = useState("");
  const [twoFactorCode, setTwoFactorCode] = useState("");
  const [searchError, setSearchError] = useState("");
  const [twoFactorError, setTwoFactorError] = useState("");
  const [isCleanupModalOpen, setIsCleanupModalOpen] = useState(false);
  const [cleanupConfirmation, setCleanupConfirmation] = useState("");
  const [cleanupError, setCleanupError] = useState("");
  const [cleanupLoading, setCleanupLoading] = useState(false);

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

  async function fetchRecipes(pageToLoad = currentPage) {
    // Recipes come from a separate backend endpoint, so we keep
    // that loading/error state separate from the chart analytics.
    try {
      setRecipesLoading(true);
      setRecipesError("");

      const result = await loadRecipes({
        query: searchTerm,
        dietType: selectedDiet,
        page: pageToLoad,
        perPage: 6,
      });

      setRecipesData(result);
    } catch (err) {
      setRecipesError(err.message || "Failed to load recipes");
    } finally {
      setRecipesLoading(false);
    }
  }

  useEffect(() => {
    // Reload recipes whenever the page, search term, or diet filter changes.
    fetchRecipes(currentPage);
  }, [currentPage, searchTerm, selectedDiet]);

  const PageHeader = () => (
    <header className="bg-blue-600 text-white shadow-sm">
      <div className="mx-auto flex max-w-7xl flex-col gap-4 px-6 py-5 md:flex-row md:items-center md:justify-between">
        <div className="space-y-1">
          <h1 className="text-3xl font-semibold">Nutritional Insights</h1>
          <h2 className="text-sm text-blue-100">
            Group 3 Diet Analytics Dashboard
          </h2>
          <h2 className="text-sm text-blue-100">
            by Maxwell Anaruagu, Rocky McGoey, and Louie Mata
          </h2>
          {!loading && analytics && (
            <p className="text-sm text-blue-100">
              Execution Time: {analytics.executionTime} ms
            </p>
          )}
        </div>

        <div className="flex flex-wrap items-center gap-3">
          {user && (
            <span className="rounded-md bg-blue-500 px-3 py-2 text-sm font-medium">
              {user.name || user.email}
            </span>
          )}
          <button
            className="rounded-md bg-slate-500 px-4 py-2 text-sm font-medium text-white hover:bg-slate-700"
            onClick={logout}
          >
            Logout
          </button>
        </div>
      </div>
    </header>
  );

  if (loading) {
    return (
      <main className="min-h-screen bg-gray-100">
        <PageHeader />
        <div className="mx-auto max-w-7xl px-6 py-8">
          <div className="rounded-xl bg-white p-6 text-gray-500 shadow-sm">
            Loading analytics...
          </div>
        </div>
      </main>
    );
  }

  if (error) {
    return (
      <main className="min-h-screen bg-gray-100">
        <PageHeader />
        <div className="mx-auto max-w-7xl px-6 py-8">
          <div className="rounded-xl bg-white p-6 text-red-500 shadow-sm">
            Error: {error}
          </div>
        </div>
      </main>
    );
  }

  if (!analytics) {
    return <div className="p-6 text-gray-500">No analytics available.</div>;
  }

  // Apply filtering to all datasets using indices
  // Use the helper function
  const filteredData = filterData(analytics, selectedDiet, searchTerm);
  const filteredLabels = filteredData.labels;

  const filteredCalories = filteredData.calories;
  const filteredWeight = filteredData.weight;
  const filteredProtein = filteredData.protein;

  const recipes = recipesData?.recipes || [];
  const pagination = recipesData?.pagination;

  // MAP for transforming normalized analytics data into chart-friendly formats.
  const barData = {
    labels: filteredLabels,
    datasets: [
      {
        label: "Calories by Diet",
        data: filteredCalories,
        backgroundColor: "#2563EB",
      },
    ],
  };

  const scatterData = {
    labels: filteredLabels,
    datasets: [
      {
        label: "Weight Trend",
        data: filteredWeight,
        borderColor: "#10B981",
        backgroundColor: "rgba(16, 185, 129, 0.2)",
      },
    ],
  };

  const pieData = {
    labels: filteredLabels,
    datasets: [
      {
        label: "Protein Distribution",
        data: filteredProtein,
        backgroundColor: ["#2563EB", "#10B981", "#F59E0B", "#8B5CF6"],
      },
    ],
  };

  // Build simple heatmap rows from the analytics arrays
  const heatmapRows = [
    { label: "Calories", values: filteredCalories },
    { label: "Weight", values: filteredWeight },
    { label: "Protein", values: filteredProtein },
  ];

  const allHeatmapValues = heatmapRows.flatMap((row) => row.values);
  const maxHeatmapValue = Math.max(...allHeatmapValues, 1);

  function getHeatmapColor(value) {
    // Higher values get a darker blue cell.
    const intensity = value / maxHeatmapValue;
    const alpha = 0.15 + intensity * 0.75;
    return `rgba(37, 99, 235, ${alpha})`;
  }
  // Handlers
  function handleSearchChange(e) {
    const nextValue = e.target.value;
    const nextError = getDietSearchError(nextValue);

    setSearchError(nextError);
    if (nextError) {
      return;
    }

    setSearchTerm(nextValue);
    setCurrentPage(1);
  }

  function handleDietChange(e) {
    setSelectedDiet(e.target.value);
    setCurrentPage(1);
  }

  function handleTwoFactorCodeChange(e) {
    const nextValue = sanitizeTwoFactorCode(e.target.value);
    setTwoFactorCode(nextValue);
    setTwoFactorError(validateTwoFactorCode(nextValue));
  }

  function handleGetInsightsClick() {
    setLoading(true);
    setAnalytics(null);
    setError("");
    setActionMessage("Refreshing nutritional insights...");

    loadAnalytics()
      .then((result) => {
        setAnalytics(result);
        setActionMessage("Nutritional insights updated.");
      })
      .catch((err) => {
        setError(err.message || "Failed to load analytics");
        setActionMessage("");
      })
      .finally(() => setLoading(false));
  }

  function handleGetRecipesClick() {
    setCurrentPage(1);
    setActionMessage("Loading recipe results...");
    fetchRecipes(1).then(() => {
      setActionMessage("Recipe results updated.");
    });
  }

  function handleGetClustersClick() {
    setClustersLoading(true);
    setClusterError("");
    setHasLoadedClusters(true);
    setActionMessage("Loading clusters...");

    loadClusters()
      .then((result) => {
        setClusterData(result.clusters || []);
        setActionMessage("Clusters loaded.");
      })
      .catch((err) => {
        setClusterError(err.message || "Failed to load clusters");
        setActionMessage("");
      })
      .finally(() => setClustersLoading(false));
  }

  function handleGoogleCardClick() {
    // TODO: if dashboard-level Google linking is added later, connect it here.
    setActionMessage("Google OAuth is available on the sign-in page.");
  }

  function handleCleanupClick() {
    setCleanupConfirmation("");
    setCleanupError("");
    setIsCleanupModalOpen(true);
  }

  function closeCleanupModal() {
    if (cleanupLoading) {
      return;
    }

    setIsCleanupModalOpen(false);
    setCleanupConfirmation("");
    setCleanupError("");
  }

  async function confirmCleanup() {
    setCleanupError("");
    setCleanupLoading(true);

    try {
      setActionMessage(
        "Delete confirmed in the UI only. No Azure resources were deleted.",
      );
      setIsCleanupModalOpen(false);
      setCleanupConfirmation("");
    } finally {
      setCleanupLoading(false);
    }
  }

  function goToPreviousPage() {
    if (pagination?.has_prev) {
      setCurrentPage((page) => page - 1);
    }
  }

  function goToNextPage() {
    if (pagination?.has_next) {
      setCurrentPage((page) => page + 1);
    }
  }

  function goToPage(pageNumber) {
    setCurrentPage(pageNumber);
  }

  function getVisiblePages() {
    if (!pagination) {
      return [1];
    }

    // Show a small sliding window of page buttons instead of every page.
    const startPage = Math.max(1, currentPage - 1);
    const endPage = Math.min(pagination.total_pages, startPage + 2);
    const adjustedStartPage = Math.max(1, endPage - 2);

    return Array.from(
      { length: endPage - adjustedStartPage + 1 },
      (_, index) => adjustedStartPage + index,
    );
  }

  function formatCalories(value) {
    if (value === null || value === undefined || Number.isNaN(Number(value))) {
      return "N/A";
    }

    return Number(value).toFixed(2).replace(/\.?0+$/, "");
  }

  // Return JSX
  return (
    <main className="min-h-screen bg-gray-100">
      <CleanupConfirmModal
        isOpen={isCleanupModalOpen}
        value={cleanupConfirmation}
        error={cleanupError}
        isSubmitting={cleanupLoading}
        confirmationText="DELETE"
        onChange={(e) => setCleanupConfirmation(e.target.value)}
        onCancel={closeCleanupModal}
        onConfirm={confirmCleanup}
      />

      <PageHeader />

      <div className="mx-auto max-w-7xl space-y-8 px-6 py-8">
        <section className="space-y-4">
          <div>
            <h2 className="text-2xl font-semibold text-gray-900">
              Explore Nutritional Insights
            </h2>
          </div>

          <div className="grid gap-6 md:grid-cols-2">
            <div className="rounded-xl bg-white p-4 shadow-sm">
              <h3 className="font-semibold text-gray-900">Bar Chart</h3>
              <p className="mb-4 text-sm text-gray-500">
                Average calorie content by diet type.
              </p>
              <BarChart chartData={barData} />
            </div>

            <div className="rounded-xl bg-white p-4 shadow-sm">
              <h3 className="font-semibold text-gray-900">Scatter Plot</h3>
              <p className="mb-4 text-sm text-gray-500">
                Simple trend view using the current weight data.
              </p>
              <LineChart chartData={scatterData} />
            </div>

            <div className="rounded-xl bg-white p-4 shadow-sm">
              <h3 className="font-semibold text-gray-900">Heatmap</h3>
              <p className="mb-4 text-sm text-gray-500">
                Compare nutrition values across the selected diet types.
              </p>
              <div className="overflow-x-auto">
                <div
                  className="grid gap-2 text-xs text-gray-500"
                  style={{
                    gridTemplateColumns: `90px repeat(${filteredLabels.length}, minmax(0, 1fr))`,
                  }}
                >
                  <div></div>
                  {filteredLabels.map((label) => (
                    <div key={label} className="text-center font-medium">
                      {label}
                    </div>
                  ))}

                  {heatmapRows.map((row) => (
                    <Fragment key={row.label}>
                      <div className="flex items-center font-medium text-gray-700">
                        {row.label}
                      </div>
                      {row.values.map((value, index) => (
                        <div
                          key={`${row.label}-${filteredLabels[index]}`}
                          className="flex h-14 items-center justify-center rounded-md text-xs font-semibold text-white"
                          style={{ backgroundColor: getHeatmapColor(value) }}
                        >
                          {value}
                        </div>
                      ))}
                    </Fragment>
                  ))}
                </div>
              </div>
            </div>

            <div className="rounded-xl bg-white p-4 shadow-sm">
              <h3 className="font-semibold text-gray-900">Pie Chart</h3>
              <p className="mb-4 text-sm text-gray-500">
                Recipe distribution by diet type.
              </p>
              <PieChart chartData={pieData} />
            </div>
          </div>
        </section>

        <section className="space-y-4">
          <h2 className="text-2xl font-semibold text-gray-900">
            Filters and Data Interaction
          </h2>

          <div className="rounded-xl bg-white p-5 shadow-sm">
            <div className="flex flex-col gap-4 md:flex-row">
              <input
                type="text"
                value={searchTerm}
                onChange={handleSearchChange}
                maxLength={40}
                aria-invalid={Boolean(searchError)}
                placeholder="Search by Diet Type"
                className={`w-full rounded-md border px-3 py-2 text-sm focus:outline-none focus:ring-2 md:max-w-sm ${
                  searchError
                    ? "border-red-300 focus:ring-red-500"
                    : "focus:ring-blue-500"
                }`}
              />

              <select
                value={selectedDiet}
                onChange={handleDietChange}
                className="w-full rounded-md border px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 md:max-w-xs"
              >
                <option value="All">All Diet Types</option>
                {analytics.labels.map((label) => (
                  <option key={label} value={label}>
                    {label}
                  </option>
                ))}
              </select>
            </div>

            {searchError && (
              <p className="mt-3 text-sm text-red-600">{searchError}</p>
            )}
          </div>
        </section>

        <section className="space-y-4">
          <h2 className="text-2xl font-semibold text-gray-900">
            API Data Interaction
          </h2>

          <div className="rounded-xl bg-white p-5 shadow-sm">
            <div className="flex flex-wrap gap-3">
              <button
                className="rounded-md bg-blue-600 px-4 py-2 text-sm font-medium text-white hover:bg-blue-700"
                onClick={handleGetInsightsClick}
              >
                Get Nutritional Insights
              </button>
              <button
                className="rounded-md bg-green-600 px-4 py-2 text-sm font-medium text-white hover:bg-green-700"
                onClick={handleGetRecipesClick}
              >
                Get Recipes
              </button>
              <button
                className="rounded-md bg-indigo-600 px-4 py-2 text-sm font-medium text-white hover:bg-indigo-700"
                onClick={handleGetClustersClick}
              >
                Get Clusters
              </button>
            </div>

            {actionMessage && (
              <p className="mt-4 text-sm text-gray-500">{actionMessage}</p>
            )}
          </div>
        </section>

        <section className="space-y-4">
          <h2 className="text-2xl font-semibold text-gray-900">
            Recipe Results
          </h2>

          <div className="rounded-xl bg-white p-5 shadow-sm">
            {recipesLoading && (
              <p className="text-sm text-gray-500">Loading recipes...</p>
            )}

            {!recipesLoading && recipesError && (
              <p className="text-sm text-red-500">{recipesError}</p>
            )}

            {!recipesLoading && !recipesError && recipes.length === 0 && (
              <p className="text-sm text-gray-500">
                No recipes found for the current search.
              </p>
            )}

            {!recipesLoading && !recipesError && recipes.length > 0 && (
              <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-3">
                {recipes.map((recipe, index) => (
                  <div
                    key={recipe.id || recipe.recipe_name || index}
                    className="rounded-lg border bg-gray-50 p-4"
                  >
                    <h3 className="font-semibold text-gray-900">
                      {recipe.recipe_name || "Recipe"}
                    </h3>
                    <p className="mt-2 text-sm text-gray-500">
                      Diet Type: {recipe.diet_type || "Not provided"}
                    </p>
                    <p className="text-sm text-gray-500">
                      Calories: {formatCalories(recipe.calories)}
                    </p>
                    <p className="text-sm text-gray-500">
                      Cuisine: {recipe.cuisine || "N/A"}
                    </p>
                  </div>
                ))}
              </div>
            )}
          </div>
        </section>

        <section className="space-y-4">
          <h2 className="text-2xl font-semibold text-gray-900">
            Cluster Results
          </h2>

          <div className="rounded-xl bg-white p-5 shadow-sm">
            {clustersLoading && (
              <p className="text-sm text-gray-500">Loading clusters...</p>
            )}

            {!clustersLoading && clusterError && (
              <p className="text-sm text-red-500">{clusterError}</p>
            )}

            {!clustersLoading &&
              !clusterError &&
              !hasLoadedClusters &&
              clusterData.length === 0 && (
                <p className="text-sm text-gray-500">
                  Click Get Clusters to load simple recipe clusters.
                </p>
              )}

            {!clustersLoading &&
              !clusterError &&
              hasLoadedClusters &&
              clusterData.length === 0 && (
                <p className="text-sm text-gray-500">
                  No cluster data was returned by the backend.
                </p>
              )}

            {!clustersLoading &&
              !clusterError &&
              clusterData.length > 0 && (
                <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-3">
                  {clusterData.map((cluster) => (
                    <div
                      key={cluster.clusterId}
                      className="rounded-lg border bg-gray-50 p-4"
                    >
                      <h3 className="font-semibold text-gray-900">
                        {cluster.label}
                      </h3>
                      <p className="mt-2 text-sm text-gray-500">
                        Cluster ID: {cluster.clusterId}
                      </p>
                      <p className="text-sm text-gray-500">
                        Recipes: {cluster.recipeCount}
                      </p>
                      <p className="text-sm text-gray-500">
                        Avg Calories: {cluster.averageCalories}
                      </p>
                      <p className="text-sm text-gray-500">
                        Avg Protein: {cluster.averageProtein ?? "N/A"}
                      </p>

                      {cluster.items?.length > 0 && (
                        <div className="mt-3">
                          <p className="text-sm font-medium text-gray-700">
                            Sample Recipes
                          </p>
                          <ul className="mt-2 space-y-2 text-sm text-gray-500">
                            {cluster.items.map((item, index) => (
                              <li key={`${cluster.clusterId}-${index}`}>
                                {item.recipe_name} ({item.calories ?? "N/A"} cal)
                              </li>
                            ))}
                          </ul>
                        </div>
                      )}
                    </div>
                  ))}
                </div>
              )}
          </div>
        </section>

        <section className="space-y-4">
          <h2 className="text-2xl font-semibold text-gray-900">
            Security &amp; Compliance
          </h2>

          <div className="rounded-xl bg-white p-5 shadow-sm">
            <h3 className="font-semibold text-gray-900">Security Status</h3>
            <p className="mt-2 text-sm text-gray-600">
              Encryption:{" "}
              <span className="font-semibold text-green-600">Enabled</span>
            </p>
            <p className="text-sm text-gray-600">
              Access Control:{" "}
              <span className="font-semibold text-green-600">Secure</span>
            </p>
            <p className="text-sm text-gray-600">
              Compliance:{" "}
              <span className="font-semibold text-green-600">
                GDPR Compliant
              </span>
            </p>
          </div>
        </section>

        <section className="space-y-4">
          <h2 className="text-2xl font-semibold text-gray-900">
            OAuth &amp; 2FA Integration
          </h2>

          <div className="rounded-xl bg-white p-5 shadow-sm">
            <h3 className="font-semibold text-gray-900">Secure Login</h3>
            <div className="mt-4 flex flex-wrap gap-3">
              <button
                className="rounded-md bg-blue-600 px-4 py-2 text-sm font-medium text-white hover:bg-blue-700"
                onClick={handleGoogleCardClick}
              >
                Login with Google
              </button>
            </div>

            <div className="mt-4 max-w-sm">
              <label className="mb-1 block text-sm text-gray-600">
                Enter 2FA Code
              </label>
              <input
                type="text"
                value={twoFactorCode}
                onChange={handleTwoFactorCodeChange}
                inputMode="text"
                maxLength={6}
                aria-invalid={Boolean(twoFactorError)}
                className={`w-full rounded-md border px-3 py-2 text-sm uppercase tracking-[0.3em] focus:outline-none focus:ring-2 ${
                  twoFactorError
                    ? "border-red-300 focus:ring-red-500"
                    : "focus:ring-blue-500"
                }`}
                placeholder="ABC123"
              />
              {twoFactorError && (
                <p className="mt-2 text-sm text-red-600">{twoFactorError}</p>
              )}
            </div>
          </div>
        </section>

        <section className="space-y-4">
          <h2 className="text-2xl font-semibold text-gray-900">
            Cloud Resource Cleanup
          </h2>

          <div className="rounded-xl bg-white p-5 shadow-sm">
            <p className="text-sm text-gray-600">
              Show a confirmation step before any future cloud cleanup action.
            </p>
            <button
              className="mt-4 rounded-md bg-red-600 px-4 py-2 text-sm font-medium text-white hover:bg-red-700"
              onClick={handleCleanupClick}
            >
              Clean Up Resources
            </button>
          </div>
        </section>

        <section className="space-y-4">
          <h2 className="text-2xl font-semibold text-gray-900">Pagination</h2>

          <div className="flex flex-wrap justify-center gap-2">
            <button
              className="rounded-md bg-gray-300 px-3 py-2 text-sm hover:bg-gray-400 disabled:cursor-not-allowed disabled:opacity-50"
              disabled={!pagination?.has_prev}
              onClick={goToPreviousPage}
            >
              Previous
            </button>

            {getVisiblePages().map((pageNumber) => (
              <button
                key={pageNumber}
                className={`rounded-md px-3 py-2 text-sm ${
                  pageNumber === currentPage
                    ? "bg-blue-600 text-white"
                    : "bg-gray-300 hover:bg-gray-400"
                }`}
                onClick={() => goToPage(pageNumber)}
              >
                {pageNumber}
              </button>
            ))}

            <button
              className="rounded-md bg-gray-300 px-3 py-2 text-sm hover:bg-gray-400 disabled:cursor-not-allowed disabled:opacity-50"
              disabled={!pagination?.has_next}
              onClick={goToNextPage}
            >
              Next
            </button>
          </div>
        </section>
      </div>

      <footer className="bg-blue-600 px-6 py-4 text-center text-sm text-white">
        Nutritional Insights Dashboard
      </footer>
    </main> // Main
  );
}
