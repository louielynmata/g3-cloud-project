// src/components/LineChart.jsx
import { Line } from "react-chartjs-2";

export default function LineChart({ chartData }) {
  return <Line data={chartData} />;
}
