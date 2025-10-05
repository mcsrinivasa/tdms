import React, { useState } from "react";

export default function HierarchyTree() {
  const [groups] = useState([{ id: 1, name: "Group A", programs: ["Program X", "Program Y"] }]);

  return (
    <div className="bg-white shadow rounded p-4">
      <h2 className="font-bold mb-2">Hierarchy</h2>
      <ul>
        {groups.map(g => (
          <li key={g.id} className="mb-2">
            <span className="font-semibold">{g.name}</span>
            <ul className="ml-4 text-sm">
              {g.programs.map((p, idx) => <li key={idx}>📦 {p}</li>)}
            </ul>
          </li>
        ))}
      </ul>
    </div>
  );
}
