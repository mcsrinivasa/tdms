import { Link } from "react-router-dom";
import { Layers, FileText, Activity, Database, BarChart3 } from "lucide-react";

export default function Sidebar() {
  return (
    <aside className="w-64 bg-card p-4 flex flex-col">
      <h1 className="text-accent font-bold text-2xl mb-6">TDMS Platform</h1>
      <nav className="flex flex-col gap-3">
        <Link to="/" className="flex items-center gap-2 hover:text-accentLight">
          <Activity size={18} /> Dashboard
        </Link>
        <Link to="/hierarchy" className="flex items-center gap-2 hover:text-accentLight">
          <Layers size={18} /> Hierarchy
        </Link>
        <Link to="/templates" className="flex items-center gap-2 hover:text-accentLight">
          <FileText size={18} /> Templates
        </Link>
        <Link to="/usage" className="flex items-center gap-2 hover:text-accentLight">
          <Database size={18} /> Usage Models
        </Link>
        <Link to="/reliability" className="flex items-center gap-2 hover:text-accentLight">
          <BarChart3 size={18} /> Reliability
        </Link>
      </nav>
    </aside>
  );
}