import { Line } from "react-chartjs-2";
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  LineElement,
  PointElement,
} from "chart.js";

ChartJS.register(CategoryScale, LinearScale, LineElement, PointElement);

export default function LineChart({ data }) {
  const chartData = {
    labels: data.labels,
    datasets: [
      {
        label: "Weight Trend",
        data: data.weight_trend,
      },
    ],
  };

  return <Line data={chartData} />;
}
