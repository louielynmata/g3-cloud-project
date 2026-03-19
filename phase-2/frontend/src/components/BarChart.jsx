import { Bar } from "react-chartjs-2";
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  BarElement,
} from "chart.js";

ChartJS.register(CategoryScale, LinearScale, BarElement);

export default function BarChart({ data }) {
  const chartData = {
    labels: data.labels,
    datasets: [
      {
        label: "Calories by Diet",
        data: data.calories_by_diet,
      },
    ],
  };

  return <Bar data={chartData} />;
}
