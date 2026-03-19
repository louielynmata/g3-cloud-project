// src/components/BarChart.jsx
import { Bar } from "react-chartjs-2";

export default function BarChart({ chartData }) {
  return <Bar data={chartData} />;
}
