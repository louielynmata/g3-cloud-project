// src/components/PieChart.jsx
import { Pie } from "react-chartjs-2";

export default function PieChart({ chartData }) {
  return <Pie data={chartData} />;
}
