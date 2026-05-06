import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";

import Navbar from "./components/Navbar.jsx";
import Admin from "./pages/Admin.jsx";
import Download from "./pages/Download.jsx";
import Home from "./pages/Home.jsx";
import Projet from "./pages/Projet.jsx";
import Upload from "./pages/Upload.jsx";

export default function App() {
  return (
    <BrowserRouter>
      <Navbar />
      <main className="app-shell">
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/upload" element={<Upload />} />
          <Route path="/projet" element={<Projet />} />
          <Route path="/download/:token" element={<Download />} />
          <Route path="/admin" element={<Admin />} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </main>
    </BrowserRouter>
  );
}
