import { useState } from "react";
import api from "../api/client";

export default function TemplateUploader() {
  const [file, setFile] = useState(null);
  const [status, setStatus] = useState("");

  const handleUpload = async () => {
    if (!file) return;
    const formData = new FormData();
    formData.append("file", file);
    try {
      const res = await api.post("/ingest/1", formData, {
        headers: { "Content-Type": "multipart/form-data" },
      });
      setStatus("Upload successful: " + JSON.stringify(res.data));
    } catch (err) {
      setStatus("Error: " + err.message);
    }
  };

  return (
    <div className="bg-card p-4 rounded-lg shadow-md">
      <h3 className="mb-2 font-bold text-accent">Upload Template</h3>
      <input type="file" onChange={(e) => setFile(e.target.files[0])} className="mb-2" />
      <button
        onClick={handleUpload}
        className="bg-accent px-3 py-1 rounded hover:bg-accentLight"
      >
        Upload
      </button>
      {status && <p className="mt-2 text-sm">{status}</p>}
    </div>
  );
}