import { useEffect, useState } from "react";
import { fetchAnalytics } from "../services/api";

import BarChart from "../components/BarChart";
import LineChart from "../components/LineChart";
import PieChart from "../components/PieChart";

export default function Dashboard() {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);

  const loadData = async () => {
    try {
      setLoading(true);

      // 🔴 For now: replace with mock if API not ready
      const result = await fetchAnalytics();

      setData(result);
    } catch (err) {
      console.error("Error fetching data:", err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  if (loading) return <h2>Loading...</h2>;

  return (
    <div style={{ padding: "20px" }}>
      <h1>Diet Analytics Dashboard</h1>

      <button onClick={loadData}>Refresh</button>

      <p>Execution Time: {data.execution_time} ms</p>

      <BarChart data={data} />
      <LineChart data={data} />
      <PieChart data={data} />
    </div>
  );
}
