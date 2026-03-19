import { Pie } from "react-chartjs-2";
import { Chart as ChartJS, ArcElement } from "chart.js";

ChartJS.register(ArcElement);

export default function PieChart({ data }) {
  const chartData = {
    labels: data.labels,
    datasets: [
      {
        label: "Protein Distribution",
        data: data.protein_distribution,
      },
    ],
  };

  return <Pie data={chartData} />;
}
