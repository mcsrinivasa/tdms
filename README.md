# TDRA Platform

This is a minimal full-stack starter for the **Test Data Management and Reliability Analysis Platform (TDRA)**.

## 📂 Structure

```
tdra-platform/
 ├── backend/            # FastAPI backend
 │    ├── app/
 │    │    ├── database.py
 │    │    ├── models.py
 │    │    ├── schemas.py
 │    │    ├── crud.py
 │    │    ├── routers/   # API endpoints split by feature
 │    │    └── main.py
 │    └── requirements.txt
 └── frontend/           # React + Vite + Tailwind frontend
      ├── src/
      │    ├── App.jsx
      │    ├── main.jsx
      │    └── components/
      ├── package.json
      └── vite.config.js
```

---

## 🚀 Backend Setup

```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload
```

The API will be available at: **http://127.0.0.1:8000**  
Interactive docs at: **http://127.0.0.1:8000/docs**

---

## 🎨 Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

Frontend runs at: **http://127.0.0.1:5173**

---

## ✨ Features Included

- **Backend**
  - Hierarchy entities (Groups, Programs, Subsystems, Components)
  - Template management & ingestion (Excel/CSV)
  - Accel model (Arrhenius) support
  - Reliability stub (Weibull fit placeholder)
  - Modular routers for future expansion

- **Frontend**
  - React + Tailwind UI
  - NavBar + Hierarchy tree view (stub data)
  - Template upload with backend integration
  - Reliability curve plot (stub with Recharts)

---

## 🔮 Next Steps

- Add authentication (JWT/OAuth)
- Build out Subsystem & Component endpoints fully
- Extend reliability analysis (Monte Carlo, usage models)
- Improve frontend with real data, not just stubs
- Deploy using Docker or cloud service

---

Happy testing & modeling! 🎉
