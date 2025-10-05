import { Routes, Route } from "react-router-dom";
import Sidebar from "./components/Sidebar";
import Header from "./components/Header";
import Dashboard from "./pages/Dashboard";
import Hierarchy from "./pages/Hierarchy";
import Templates from "./pages/Templates";
import Usage from "./pages/Usage";
import Reliability from "./pages/Reliability";

function App() {
  return (
    <div className="flex bg-background text-white min-h-screen">
      <Sidebar />
      <div className="flex flex-col flex-1">
        <Header />
        <main className="p-6">
          <Routes>
            <Route path="/" element={<Dashboard />} />
            <Route path="/hierarchy" element={<Hierarchy />} />
            <Route path="/templates" element={<Templates />} />
            <Route path="/usage" element={<Usage />} />
            <Route path="/reliability" element={<Reliability />} />
          </Routes>
        </main>
      </div>
    </div>
  );
}

export default App;