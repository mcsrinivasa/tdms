import React from "react";
import { LineChart, Line, CartesianGrid, XAxis, YAxis, Tooltip } from "recharts";

export default function PlotStub() {
  const data = [
    { time: 1, reliability: 0.99 },
    { time: 2, reliability: 0.95 },
    { time: 3, reliability: 0.88 },
    { time: 4, reliability: 0.75 },
  ];

  return (
    <div className="bg-white shadow rounded p-4">
      <h2 className="font-bold mb-2">Reliability Curve (Stub)</h2>
      <LineChart width={500} height={300} data={data}>
        <Line type="monotone" dataKey="reliability" stroke="#8884d8" />
        <CartesianGrid stroke="#ccc" />
        <XAxis dataKey="time" />
        <YAxis />
        <Tooltip />
      </LineChart>
    </div>
  );
}
