import { LineChart, Line, CartesianGrid, XAxis, YAxis, Tooltip, ResponsiveContainer } from "recharts";

const sampleData = [
  { time: 100, reliability: 0.95 },
  { time: 200, reliability: 0.90 },
  { time: 400, reliability: 0.80 },
  { time: 800, reliability: 0.60 },
  { time: 1200, reliability: 0.45 },
];

export default function ReliabilityChart() {
  return (
    <div className="bg-card p-4 rounded-lg shadow-md">
      <h3 className="mb-3 font-bold text-accent">System Reliability Curve</h3>
      <ResponsiveContainer width="100%" height={300}>
        <LineChart data={sampleData}>
          <CartesianGrid stroke="#333" />
          <XAxis dataKey="time" />
          <YAxis />
          <Tooltip />
          <Line type="monotone" dataKey="reliability" stroke="#ef5350" strokeWidth={2} />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}